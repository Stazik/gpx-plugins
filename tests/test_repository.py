import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGINS = sorted(path for path in (ROOT / "plugins").iterdir() if path.is_dir())


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


class RepositoryTest(unittest.TestCase):
    def test_every_plugin_is_in_every_marketplace(self):
        claude = {entry["name"]: entry["source"] for entry in load(ROOT / ".claude-plugin/marketplace.json")["plugins"]}
        copilot = {entry["name"]: entry["source"] for entry in load(ROOT / ".github/plugin/marketplace.json")["plugins"]}
        codex = {entry["name"]: entry["source"]["path"] for entry in load(ROOT / ".agents/plugins/marketplace.json")["plugins"]}
        expected = {plugin.name: f"./plugins/{plugin.name}" for plugin in PLUGINS}
        self.assertEqual(claude, expected)
        self.assertEqual(copilot, expected)
        self.assertEqual(codex, expected)

    def test_marketplace_descriptions_match_the_plugins(self):
        for path in [".claude-plugin/marketplace.json", ".github/plugin/marketplace.json"]:
            for entry in load(ROOT / path)["plugins"]:
                with self.subTest(marketplace=path, plugin=entry["name"]):
                    plugin = load(ROOT / entry["source"] / ".claude-plugin/plugin.json")
                    self.assertEqual(entry["description"], plugin["description"])

    def test_marketplaces_have_the_same_name(self):
        names = {load(ROOT / path)["name"] for path in
                 [".claude-plugin/marketplace.json", ".github/plugin/marketplace.json", ".agents/plugins/marketplace.json"]}
        self.assertEqual(names, {"gamepix"})

    def test_plugin_manifests_agree(self):
        for plugin in PLUGINS:
            with self.subTest(plugin=plugin.name):
                claude = load(plugin / ".claude-plugin/plugin.json")
                codex = load(plugin / ".codex-plugin/plugin.json")
                self.assertEqual(claude["name"], plugin.name)
                self.assertEqual(codex["name"], plugin.name)
                self.assertRegex(claude["version"], r"^\d+\.\d+\.\d+$")
                self.assertEqual(claude["version"], codex["version"])
                self.assertEqual(claude["description"], codex["description"])
                for field in ["skills", "mcpServers"]:
                    if field in codex:
                        self.assertTrue((plugin / codex[field]).exists(), codex[field])
                if (plugin / ".mcp.json").exists():
                    self.assertTrue(load(plugin / ".mcp.json")["mcpServers"])

    def test_every_skill_has_a_valid_skill_file(self):
        skills = list(ROOT.glob("plugins/*/skills/*/SKILL.md"))
        self.assertTrue(skills)
        names = [path.parent.name for path in skills]
        self.assertEqual(len(names), len(set(names)), "skill names must be unique in all plugins")
        for path in skills:
            with self.subTest(skill=path.parent.name):
                front = re.match(r"^---\n(.*?)\n---\n", path.read_text(encoding="utf-8"), re.DOTALL)
                self.assertIsNotNone(front, "SKILL.md must start with YAML front matter")
                fields = dict(line.split(":", 1) for line in front.group(1).splitlines() if ":" in line)
                self.assertEqual(fields.get("name", "").strip(), path.parent.name)
                self.assertRegex(path.parent.name, r"^[a-z0-9]+(-[a-z0-9]+)*$")
                self.assertTrue(0 < len(fields.get("description", "").strip()) <= 1024)
                for link in re.findall(r"(?:`|<skill-dir>/)((?:references|scripts)/[^`\s]+)", path.read_text(encoding="utf-8")):
                    self.assertTrue((path.parent / link).exists(), link)

    def test_opencode_plugin_adds_skills_and_server(self):
        package = load(ROOT / "package.json")
        plugin = load(ROOT / "plugins/gamepix-tools/.claude-plugin/plugin.json")
        self.assertEqual(package["version"], plugin["version"])
        self.assertEqual(package["description"], plugin["description"])
        if not shutil.which("node"):
            self.skipTest("node is not installed")
        script = """
const { default: plugin } = await import(process.argv[1]);
const skills = [];
const servers = new Map();
await plugin.setup({
  skill: { transform: async (callback) => callback({ add: (skill) => skills.push(skill) }) },
  mcp: { transform: async (callback) => callback(servers) },
});
console.log(JSON.stringify({ skills, servers: Object.fromEntries(servers) }));
"""
        entry = (ROOT / package["exports"]).as_uri()
        result = json.loads(subprocess.run(["node", "--input-type=module", "-e", script, entry],
                                           check=True, capture_output=True, text=True).stdout)
        folders = {path.parent.name for path in ROOT.glob("plugins/gamepix-tools/skills/*/SKILL.md")}
        self.assertEqual({skill["id"] for skill in result["skills"]}, folders)
        for skill in result["skills"]:
            self.assertEqual(skill["name"], skill["id"])
            self.assertTrue(skill["description"] and skill["content"].strip())
        url = load(ROOT / "plugins/gamepix-tools/.mcp.json")["mcpServers"]["gamepix"]["url"]
        self.assertEqual(result["servers"], {"gamepix": {"type": "remote", "url": url}})

    def test_readme_links_exist(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        anchors = {re.sub(r"[^a-z0-9 -]", "", heading.lower()).replace(" ", "-")
                   for heading in re.findall(r"^#+ (.+)$", text, re.MULTILINE)}
        for link in re.findall(r"\]\(([^)]+)\)", text):
            with self.subTest(link=link):
                if link.startswith("#"):
                    self.assertIn(link[1:], anchors)
                elif not link.startswith("https://"):
                    self.assertTrue((ROOT / link).exists())


if __name__ == "__main__":
    unittest.main()
