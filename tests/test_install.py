import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(arguments, cwd, home):
    environment = dict(os.environ, HOME=str(home), USERPROFILE=str(home))
    return subprocess.run([sys.executable, str(ROOT / "install.py"), *arguments], cwd=str(cwd), env=environment,
                          capture_output=True, text=True)


class InstallTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.home = Path(self.temp.name) / "home"
        self.game = Path(self.temp.name) / "game"
        self.home.mkdir()
        self.game.mkdir()

    def tearDown(self):
        self.temp.cleanup()

    def test_installs_into_the_current_folder_by_default(self):
        result = run([], self.game, self.home)
        self.assertEqual(result.returncode, 0, result.stderr)
        for folder in [".agents/skills", ".claude/skills"]:
            self.assertTrue((self.game / folder / "gamepix-unity-build/SKILL.md").is_file(), folder)
        self.assertFalse((self.home / ".claude").exists())

    def test_installs_again_and_removes(self):
        self.assertEqual(run(["--agents", "agents"], self.game, self.home).returncode, 0)
        self.assertEqual(run(["--agents", "agents", "--copy"], self.game, self.home).returncode, 0)
        self.assertFalse((self.game / ".agents/skills/gamepix-unity-build").is_symlink())
        self.assertEqual(run(["--agents", "agents", "--remove"], self.game, self.home).returncode, 0)
        self.assertFalse(os.path.lexists(self.game / ".agents/skills/gamepix-unity-build"))

    def test_project_option_selects_another_folder(self):
        result = run(["--project", str(self.game), "--agents", "opencode"], self.home, self.home)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.game / ".opencode/skills/gamepix-unity-build/SKILL.md").is_file())

    def test_global_installs_into_the_home_folder(self):
        result = run(["--global", "--agents", "claude,codex"], self.game, self.home)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.home / ".claude/skills/gamepix-unity-build/SKILL.md").is_file())
        self.assertTrue((self.home / ".codex/skills/gamepix-unity-build/SKILL.md").is_file())
        self.assertFalse((self.game / ".claude").exists())

    def test_refuses_to_install_into_this_repository(self):
        for folder in [ROOT, ROOT / "plugins"]:
            with self.subTest(folder=folder):
                self.assertEqual(run([], folder, self.home).returncode, 1)

    def test_refuses_unknown_skills_and_agents(self):
        self.assertEqual(run(["--skills", "nope"], self.game, self.home).returncode, 1)
        self.assertEqual(run(["--agents", "nope"], self.game, self.home).returncode, 1)
        self.assertFalse((self.game / ".agents").exists())


if __name__ == "__main__":
    unittest.main()
