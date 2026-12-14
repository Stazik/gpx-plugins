#!/usr/bin/env python3
"""GamePix Unity plugin helper: info, check, install, build, verify. Prints JSON to stdout."""
import argparse
import json
import os
import platform
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

CHECK_URL = "https://rt.gamepix.com/unity/plugin/get?unity={unity}&plugin={plugin}"
EDITOR_OPEN = ("Unity Editor has the project open (Temp/UnityLockfile exists). Close it first. "
               "If Unity is closed, Unity stopped unexpectedly: delete Temp/UnityLockfile.")
MODES = {
    "build": "GamePix.Editor.BuildWindow.Build",
    "compressed": "GamePix.Editor.BuildWindow.CompressedResourceBuild",
    "default": "GamePix.Editor.BuildWindow.DefaultResourceBuild",
}


def fail(message):
    print(json.dumps({"ok": False, "error": message}, indent=2))
    sys.exit(1)


def read_match(path, pattern):
    if not path.is_file():
        return None
    match = re.search(pattern, path.read_text(encoding="utf-8", errors="replace"), re.MULTILINE)
    return match.group(1) if match else None


def project_info(project):
    if not (project / "Assets").is_dir() or not (project / "ProjectSettings").is_dir():
        fail(f"Not a Unity project: {project}")
    settings = project / "ProjectSettings" / "ProjectSettings.asset"
    return {
        "project": str(project),
        "unityVersion": read_match(project / "ProjectSettings" / "ProjectVersion.txt", r"^m_EditorVersion:\s*(\S+)"),
        "pluginVersion": read_match(project / "Assets/Plugins/GamePix/Editor/ApplicationInfo.cs",
                                    r'pluginVersion\s*=>\s*"([^"]+)"'),
        "defaultScreenWidthWeb": read_match(settings, r"^\s*defaultScreenWidthWeb:\s*(\d+)"),
        "defaultScreenHeightWeb": read_match(settings, r"^\s*defaultScreenHeightWeb:\s*(\d+)"),
        # QUIRK: Unity keeps Temp/UnityLockfile only while the Editor has the project open.
        "editorOpen": (project / "Temp" / "UnityLockfile").exists(),
    }


def check_version(info):
    if not info["unityVersion"]:
        fail("Can't read m_EditorVersion from ProjectSettings/ProjectVersion.txt")
    url = CHECK_URL.format(unity=urllib.parse.quote(info["unityVersion"]),
                           plugin=urllib.parse.quote(info["pluginVersion"] or "0"))
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            data = json.load(response)
    except (urllib.error.URLError, ValueError, OSError) as error:
        return {"checkFailed": str(error)}
    return {"lastVersion": bool(data.get("lastVersion")) and info["pluginVersion"] is not None,
            "url": data.get("url")}


def is_gamepix_https(url):
    parsed = urllib.parse.urlparse(url)
    host = (parsed.hostname or "").lower()
    return parsed.scheme == "https" and (host == "gamepix.com" or host.endswith(".gamepix.com"))


class GamepixOnlyRedirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_url):
        if not is_gamepix_https(new_url):
            raise urllib.error.URLError(f"Redirect to a non-GamePix URL refused: {new_url}")
        return super().redirect_request(request, fp, code, message, headers, new_url)


def validate_archive(archive_path):
    if not zipfile.is_zipfile(archive_path):
        fail(f"Not a .zip archive: {archive_path}")
    with zipfile.ZipFile(archive_path) as archive:
        for entry in archive.infolist():
            name = entry.filename
            # SAFETY: the high 16 bits of external_attr hold the Unix mode; 0o120000 marks a symlink.
            is_symlink = (entry.external_attr >> 16) & 0o170000 == 0o120000
            if (name.startswith(("/", "\\")) or re.match(r"^[A-Za-z]:", name) or "\\" in name
                    or ".." in name.split("/") or is_symlink
                    or not (name in ("Plugins/", "Plugins/GamePix.meta") or name.startswith("Plugins/GamePix/"))):
                fail(f"Unsafe or unexpected archive entry: {name}")


def remove_read_only(function, path, _):
    # QUIRK: on Windows, rmtree cannot delete read-only files (for example, from Perforce).
    os.chmod(path, stat.S_IWRITE)
    function(path)


def install(project, url, zip_path):
    info = project_info(project)
    if info["editorOpen"]:
        fail(EDITOR_OPEN)
    if not url and not zip_path:
        result = check_version(info)
        if "checkFailed" in result:
            fail("Version check failed: " + result["checkFailed"])
        url = result["url"]
    with tempfile.TemporaryDirectory(prefix="gamepix-plugin-") as temp:
        temp = Path(temp)
        if url:
            if not is_gamepix_https(url):
                fail(f"Download refused, the URL is not https://*.gamepix.com: {url}")
            zip_path = temp / "plugin.zip"
            try:
                with urllib.request.build_opener(GamepixOnlyRedirects).open(url, timeout=120) as response, \
                        open(zip_path, "wb") as output:
                    shutil.copyfileobj(response, output)
            except (urllib.error.URLError, OSError) as error:
                fail(f"Download failed: {error}. Ask the user to download {url} and pass --zip <path>.")
        validate_archive(zip_path)
        extracted = temp / "extracted"
        with zipfile.ZipFile(zip_path) as archive:
            archive.extractall(extracted)
        if not (extracted / "Plugins" / "GamePix").is_dir():
            fail("Archive has no Plugins/GamePix folder")
        plugins = project / "Assets" / "Plugins"
        if (plugins / "GamePix").exists():
            # QUIRK: Python 3.12 replaced the onerror argument with onexc.
            shutil.rmtree(plugins / "GamePix", **{"onexc" if sys.version_info >= (3, 12) else "onerror": remove_read_only})
        (plugins / "GamePix.meta").unlink(missing_ok=True)
        plugins.mkdir(parents=True, exist_ok=True)
        shutil.copytree(extracted / "Plugins" / "GamePix", plugins / "GamePix")
        if (extracted / "Plugins" / "GamePix.meta").is_file():
            shutil.copy2(extracted / "Plugins" / "GamePix.meta", plugins / "GamePix.meta")
    return {"previousVersion": info["pluginVersion"], "installedVersion": project_info(project)["pluginVersion"],
            "source": url or str(zip_path)}


def find_unity(version):
    home = Path.home()
    system = platform.system()
    if system == "Windows":
        roots = [Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Unity" / "Hub" / "Editor"]
        settings = Path(os.environ.get("APPDATA", home / "AppData" / "Roaming")) / "UnityHub"
        executable = Path("Editor") / "Unity.exe"
    elif system == "Darwin":
        roots = [Path("/Applications/Unity/Hub/Editor")]
        settings = home / "Library" / "Application Support" / "UnityHub"
        executable = Path("Unity.app") / "Contents" / "MacOS" / "Unity"
    else:
        roots = [home / "Unity" / "Hub" / "Editor"]
        settings = home / ".config" / "UnityHub"
        executable = Path("Editor") / "Unity"
    try:
        # QUIRK: Unity Hub stores its custom editor folder as a bare JSON string.
        custom = json.loads((settings / "secondaryInstallPath.json").read_text(encoding="utf-8"))
        if isinstance(custom, str) and custom:
            roots.insert(0, Path(custom))
    except (OSError, ValueError):
        pass
    return next((str(root / version / executable) for root in roots if (root / version / executable).is_file()), None)


def verify(project, unity_version, since=0.0):
    html5 = project / "html5"
    version = re.match(r"(\d+)\.(\d+)", unity_version or "")
    library = "libunity-gpx.bc" if version and (int(version[1]), int(version[2])) < (2021, 2) else "libunity-gpx.a"
    required = ["index.html", "Build/appinfo.json", "Build/MethodMap.tsv", f"Build/{library}"]
    packages = sorted((path for path in html5.glob("*.gpx") if path.stat().st_mtime >= since),
                      key=lambda path: path.stat().st_mtime) if html5.is_dir() else []
    missing = [name for name in required if not (html5 / name).is_file() or (html5 / name).stat().st_size == 0]
    return {"package": str(packages[-1]) if packages else None, "missingOrEmpty": missing,
            "succeeded": bool(packages) and not missing}


def build(project, mode, unity, log):
    info = project_info(project)
    if info["editorOpen"]:
        fail(EDITOR_OPEN)
    if not info["pluginVersion"]:
        fail("GamePix plugin is not installed. Run the install command first.")
    unity = unity or find_unity(info["unityVersion"] or "")
    if not unity:
        fail(f"Unity {info['unityVersion']} not found in the Unity Hub folders. Pass --unity <path>.")
    log = Path(log).resolve() if log else Path(tempfile.gettempdir()) / f"GamePix-build-{mode}-{int(time.time())}.log"
    if log.exists() or (project / "html5").resolve() in log.parents:
        fail(f"Use a new log path outside html5: {log}")
    started = time.time() - 1
    exit_code = subprocess.call([unity, "-batchmode", "-quit", "-projectPath", str(project), "-buildTarget", "WebGL",
                                 "-executeMethod", MODES[mode], "-logFile", str(log)])
    text = log.read_text(encoding="utf-8", errors="replace") if log.is_file() else ""
    result = verify(project, info["unityVersion"], started)
    return {"mode": mode, "method": MODES[mode], "exitCode": exit_code, "log": str(log),
            "unsupportedUnity": "This plugin version doesn't support Unity" in text,
            "compileErrors": sorted(set(re.findall(r"^.*error CS\d+.*$", text, re.MULTILINE)))[:20],
            **result, "succeeded": exit_code == 0 and result["succeeded"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("info", "check", "install", "build", "verify"):
        command = commands.add_parser(name)
        command.add_argument("project", type=lambda value: Path(value).resolve())
        if name == "install":
            command.add_argument("--url", help="plugin .zip URL (default: from the version check)")
            command.add_argument("--zip", type=Path, help="local plugin .zip instead of a download")
        if name == "build":
            command.add_argument("--mode", choices=MODES, default="build")
            command.add_argument("--unity", help="path to the Unity Editor executable")
            command.add_argument("--log", help="new log file path outside html5")
    args = parser.parse_args()
    if args.command == "info":
        result = project_info(args.project)
    elif args.command == "check":
        info = project_info(args.project)
        result = {"unityVersion": info["unityVersion"], "installedVersion": info["pluginVersion"], **check_version(info)}
    elif args.command == "install":
        result = install(args.project, args.url, args.zip)
    elif args.command == "build":
        result = build(args.project, args.mode, args.unity, args.log)
    else:
        result = verify(args.project, project_info(args.project)["unityVersion"])
    print(json.dumps({"ok": result.get("succeeded", True), **result}, indent=2))
    sys.exit(0 if result.get("succeeded", True) else 1)


if __name__ == "__main__":
    main()
