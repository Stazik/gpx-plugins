import contextlib
import importlib.util
import io
import json
import os
import platform
import stat
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parents[1] / "plugins/gamepix-tools/skills/gamepix-unity-build/scripts/gpx_unity.py"
spec = importlib.util.spec_from_file_location("gpx_unity", SCRIPT)
gpx_unity = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gpx_unity)

FAKE_UNITY = '''
import sys
from pathlib import Path
args = sys.argv[1:]
project = Path(args[args.index("-projectPath") + 1])
log = Path(args[args.index("-logFile") + 1])
if "{mode}" == "compile-error":
    log.write_text("Assets/Game.cs(1,1): error CS0246: The type or namespace name 'Foo' could not be found\\n")
    sys.exit(1)
html5 = project / "html5"
(html5 / "Build").mkdir(parents=True, exist_ok=True)
for name in ["index.html", "Build/appinfo.json", "Build/MethodMap.tsv", "Build/libunity-gpx.a", "Game_1.0_1.gpx"]:
    (html5 / name).write_text("x")
log.write_text("Build succeeded. " + args[args.index("-executeMethod") + 1])
'''


def make_project(root, unity_version="2022.3.10f1"):
    project = Path(root) / "Game"
    (project / "Assets").mkdir(parents=True)
    (project / "ProjectSettings").mkdir()
    (project / "ProjectSettings/ProjectVersion.txt").write_text(f"m_EditorVersion: {unity_version}\n", encoding="utf-8")
    (project / "ProjectSettings/ProjectSettings.asset").write_text(
        "PlayerSettings:\n  defaultScreenWidthWeb: 960\n  defaultScreenHeightWeb: 600\n", encoding="utf-8")
    return project


def make_zip(path, entries):
    with zipfile.ZipFile(path, "w") as archive:
        for name, content in entries.items():
            entry = zipfile.ZipInfo(name)
            # QUIRK: on Windows, ZipInfo replaces "\\" with "/"; keep the raw name, as a foreign archive can have it.
            entry.filename = name
            archive.writestr(entry, content)
    return path


def plugin_zip(path, version):
    return make_zip(path, {
        "Plugins/": "",
        "Plugins/GamePix/Editor/ApplicationInfo.cs": f'public static string pluginVersion => "{version}";',
        "Plugins/GamePix.meta": "meta",
    })


def make_fake_unity(folder, mode="ok"):
    script = Path(folder) / "fake_unity.py"
    script.write_text(FAKE_UNITY.replace("{mode}", mode), encoding="utf-8")
    if os.name == "nt":
        launcher = Path(folder) / "Unity.bat"
        launcher.write_text(f'@"{sys.executable}" "{script}" %*\r\n', encoding="utf-8")
    else:
        launcher = Path(folder) / "Unity"
        launcher.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{script}" "$@"\n', encoding="utf-8")
        launcher.chmod(0o755)
    return str(launcher)


class GpxUnityTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.project = make_project(self.root)
        quiet = contextlib.redirect_stdout(io.StringIO())
        quiet.__enter__()
        self.addCleanup(quiet.__exit__, None, None, None)

    def tearDown(self):
        self.temp.cleanup()

    def test_info_reads_project_settings(self):
        info = gpx_unity.project_info(self.project)
        self.assertEqual(info["unityVersion"], "2022.3.10f1")
        self.assertIsNone(info["pluginVersion"])
        self.assertEqual((info["defaultScreenWidthWeb"], info["defaultScreenHeightWeb"]), ("960", "600"))
        self.assertFalse(info["editorOpen"])

    def test_info_refuses_a_folder_that_is_not_a_unity_project(self):
        with self.assertRaises(SystemExit):
            gpx_unity.project_info(self.root)

    def test_only_gamepix_https_urls_are_allowed(self):
        self.assertTrue(gpx_unity.is_gamepix_https("https://integration.gamepix.com/a.zip"))
        self.assertTrue(gpx_unity.is_gamepix_https("https://gamepix.com/a.zip"))
        self.assertFalse(gpx_unity.is_gamepix_https("http://integration.gamepix.com/a.zip"))
        self.assertFalse(gpx_unity.is_gamepix_https("https://gamepix.com.evil.com/a.zip"))
        self.assertFalse(gpx_unity.is_gamepix_https("https://evilgamepix.com/a.zip"))

    def test_archive_with_unsafe_entries_is_refused(self):
        for name in ["../evil.txt", "Plugins/GamePix/../../evil.txt", "/etc/evil", "C:/evil.txt",
                     "Plugins\\..\\..\\evil.txt", "Assets/evil.txt"]:
            with self.subTest(name=name), self.assertRaises(SystemExit):
                gpx_unity.validate_archive(make_zip(self.root / "bad.zip", {name: "x"}))

    def test_archive_with_a_symbolic_link_is_refused(self):
        with zipfile.ZipFile(self.root / "link.zip", "w") as archive:
            entry = zipfile.ZipInfo("Plugins/GamePix/link")
            entry.external_attr = (stat.S_IFLNK | 0o777) << 16
            archive.writestr(entry, "/etc/passwd")
        with self.assertRaises(SystemExit):
            gpx_unity.validate_archive(self.root / "link.zip")

    def test_install_replaces_the_plugin_and_keeps_other_plugins(self):
        old = self.project / "Assets/Plugins/GamePix"
        (old / "Editor").mkdir(parents=True)
        (old / "Editor/ApplicationInfo.cs").write_text('pluginVersion => "6.0";', encoding="utf-8")
        (old / "Removed.cs").write_text("x", encoding="utf-8")
        (old / "Removed.cs").chmod(stat.S_IREAD)
        (self.project / "Assets/Plugins/Other.dll").write_text("x", encoding="utf-8")
        result = gpx_unity.install(self.project, None, plugin_zip(self.root / "plugin.zip", "9.9"))
        self.assertEqual((result["previousVersion"], result["installedVersion"]), ("6.0", "9.9"))
        self.assertFalse((old / "Removed.cs").exists())
        self.assertTrue((self.project / "Assets/Plugins/GamePix.meta").is_file())
        self.assertTrue((self.project / "Assets/Plugins/Other.dll").is_file())

    def test_install_and_build_refuse_while_the_editor_is_open(self):
        (self.project / "Temp").mkdir()
        (self.project / "Temp/UnityLockfile").write_text("", encoding="utf-8")
        with self.assertRaises(SystemExit):
            gpx_unity.install(self.project, None, plugin_zip(self.root / "plugin.zip", "9.9"))
        with self.assertRaises(SystemExit):
            gpx_unity.build(self.project, "build", None, None)

    def test_verify_needs_a_new_package_and_all_required_files(self):
        self.assertFalse(gpx_unity.verify(self.project, "2022.3.10f1")["succeeded"])
        html5 = self.project / "html5"
        (html5 / "Build").mkdir(parents=True)
        for name in ["index.html", "Build/appinfo.json", "Build/MethodMap.tsv", "Build/libunity-gpx.a", "a.gpx"]:
            (html5 / name).write_text("x", encoding="utf-8")
        self.assertTrue(gpx_unity.verify(self.project, "2022.3.10f1")["succeeded"])
        self.assertEqual(gpx_unity.verify(self.project, "2020.3.1f1")["missingOrEmpty"], ["Build/libunity-gpx.bc"])
        self.assertIsNone(gpx_unity.verify(self.project, "2022.3.10f1", since=4102444800)["package"])
        (html5 / "index.html").write_text("", encoding="utf-8")
        self.assertEqual(gpx_unity.verify(self.project, "2022.3.10f1")["missingOrEmpty"], ["index.html"])

    def test_build_runs_unity_and_checks_the_result(self):
        gpx_unity.install(self.project, None, plugin_zip(self.root / "plugin.zip", "9.9"))
        result = gpx_unity.build(self.project, "compressed", make_fake_unity(self.root), str(self.root / "a.log"))
        self.assertTrue(result["succeeded"], result)
        self.assertEqual(result["method"], "GamePix.Editor.BuildWindow.CompressedResourceBuild")
        self.assertIn("CompressedResourceBuild", Path(result["log"]).read_text(encoding="utf-8"))

    def test_build_reports_compile_errors(self):
        gpx_unity.install(self.project, None, plugin_zip(self.root / "plugin.zip", "9.9"))
        result = gpx_unity.build(self.project, "build", make_fake_unity(self.root, "compile-error"), str(self.root / "b.log"))
        self.assertFalse(result["succeeded"])
        self.assertEqual(result["exitCode"], 1)
        self.assertEqual(len(result["compileErrors"]), 1)

    def test_build_refuses_an_old_log_path_or_a_log_inside_html5(self):
        gpx_unity.install(self.project, None, plugin_zip(self.root / "plugin.zip", "9.9"))
        (self.root / "old.log").write_text("", encoding="utf-8")
        for log in [self.root / "old.log", self.project / "html5" / "a.log"]:
            with self.subTest(log=log), self.assertRaises(SystemExit):
                gpx_unity.build(self.project, "build", make_fake_unity(self.root), str(log))

    def test_find_unity_reads_the_custom_unity_hub_folder(self):
        system = platform.system()
        if system == "Windows":
            settings = self.root / "AppData/UnityHub"
            executable = Path("Editor/Unity.exe")
        elif system == "Darwin":
            settings = self.root / "Library/Application Support/UnityHub"
            executable = Path("Unity.app/Contents/MacOS/Unity")
        else:
            settings = self.root / ".config/UnityHub"
            executable = Path("Editor/Unity")
        editors = self.root / "Custom Editors"
        (editors / "2022.3.10f1" / executable).parent.mkdir(parents=True)
        (editors / "2022.3.10f1" / executable).write_text("", encoding="utf-8")
        settings.mkdir(parents=True)
        (settings / "secondaryInstallPath.json").write_text(json.dumps(str(editors)), encoding="utf-8")
        with mock.patch.object(Path, "home", return_value=self.root), \
                mock.patch.dict(os.environ, {"APPDATA": str(self.root / "AppData")}):
            self.assertEqual(gpx_unity.find_unity("2022.3.10f1"), str(editors / "2022.3.10f1" / executable))
            self.assertIsNone(gpx_unity.find_unity("2000.1.1f1"))


@unittest.skipUnless(os.environ.get("GPX_NETWORK_TESTS"), "set GPX_NETWORK_TESTS=1 to call the GamePix servers")
class GamepixServerTest(unittest.TestCase):
    def test_check_and_install_the_latest_plugin(self):
        with tempfile.TemporaryDirectory() as temp:
            project = make_project(temp)
            missing = gpx_unity.check_version(gpx_unity.project_info(project))
            self.assertFalse(missing["lastVersion"])
            self.assertTrue(gpx_unity.is_gamepix_https(missing["url"]), missing)
            gpx_unity.install(project, None, None)
            self.assertTrue(gpx_unity.check_version(gpx_unity.project_info(project))["lastVersion"])


if __name__ == "__main__":
    unittest.main()
