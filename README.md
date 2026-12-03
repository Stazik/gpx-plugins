# gpx-plugins

GamePix plugins for AI coding agents. There is one plugin for each game engine. The plugins contain skills in the open [Agent Skills](https://agentskills.io) format: a folder with a `SKILL.md` file.

## Plugins

| Plugin | Engine | Skills | What it does |
| --- | --- | --- | --- |
| [`gamepix-unity-tools`](plugins/gamepix-unity-tools) | Unity, Tuanjie | [`gamepix-unity`](plugins/gamepix-unity-tools/skills/gamepix-unity/SKILL.md) | Checks if the GamePix Unity plugin is in the project. Installs the plugin if it is missing and updates it if it is outdated. Builds the GamePix WebGL package (`.gpx`) in batch mode and checks the result. |

Requirements for `gamepix-unity-tools`:

- Python 3.8 or later. The helper script uses only the standard library.
- The Unity Editor version of the project, with WebGL Build Support. The script finds editors in the default Unity Hub folder. For other locations, the agent asks for the path.

## Install

### As a plugin

The repository is a plugin marketplace with the name `gamepix`. Add the marketplace once, then install the plugin for your engine. The format is `<plugin>@<marketplace>`.

| Agent | Install | Update | Remove |
| --- | --- | --- | --- |
| Claude Code | `claude plugin marketplace add Stazik/gpx-plugins`<br>`claude plugin install gamepix-unity-tools@gamepix` | `claude plugin marketplace update gamepix` | `claude plugin uninstall gamepix-unity-tools@gamepix` |
| Codex | `codex plugin marketplace add Stazik/gpx-plugins`<br>`codex plugin add gamepix-unity-tools@gamepix` | `codex plugin marketplace upgrade gamepix` | `codex plugin remove gamepix-unity-tools@gamepix` |
| GitHub Copilot CLI | `copilot plugin marketplace add Stazik/gpx-plugins`<br>`copilot plugin install gamepix-unity-tools@gamepix` | | `copilot plugin uninstall gamepix-unity-tools` |

In Claude Code, you can also type the same commands as `/plugin marketplace add ...` and `/plugin install ...` in the prompt.

### For one project only

Claude Code can enable the plugin for one project. Run these commands in the project folder:

```sh
claude plugin marketplace add Stazik/gpx-plugins --scope project
claude plugin install gamepix-unity-tools@gamepix --scope project
```

The commands write `.claude/settings.json` in the project. Commit this file: Claude Code then offers the plugin to each person who opens the project. In other projects, the plugin stays disabled. Use `--scope local` instead to keep the setting only on your computer (`.claude/settings.local.json`, not committed).

Codex has no project scope for plugins. For one project in Codex or other agents, run `install.py` in the project folder (see below).

### As skills

Use this way for OpenCode, Gemini CLI and other agents that read `SKILL.md` folders but have no plugin marketplace for this repository. Python 3.8 or later is necessary. On Windows, use `py` instead of `python3`.

```sh
git clone https://github.com/Stazik/gpx-plugins.git ~/gpx-plugins

cd <path-to-game>
python3 ~/gpx-plugins/install.py              # only this project (the current folder)
python3 ~/gpx-plugins/install.py --global     # all projects of the current user
```

Without `--global`, the installer installs into the current folder. To select another project folder, use `--project <path>`. The installer stops if the project folder is inside the `gpx-plugins` repository.

| Option | Meaning |
| --- | --- |
| `--project` | Project folder. Default: the current folder. |
| `--agents` | Comma-separated targets. Default: `agents,claude`. |
| `--skills` | Comma-separated skill names. Default: all skills. |
| `--copy` | Copy the skill folders. By default the installer makes symbolic links, so `git pull` updates the skills. On Windows it always copies. |
| `--remove` | Remove the skills from the targets. |

| Target | Global folder | Project folder | Agents |
| --- | --- | --- | --- |
| `agents` | `~/.agents/skills` | `.agents/skills` | Codex, OpenCode and other agents that read the shared folder |
| `claude` | `~/.claude/skills` | `.claude/skills` | Claude Code |
| `codex` | `~/.codex/skills` | `.codex/skills` | Older Codex versions |
| `opencode` | `~/.config/opencode/skills` | `.opencode/skills` | OpenCode |
| `gemini` | `~/.gemini/skills` | `.gemini/skills` | Gemini CLI |

To update: run `git pull`. If you installed with `--copy` or on Windows, run the installer again.

### OpenCode

OpenCode plugins are npm packages and install only for the user, so this repository has no OpenCode plugin. OpenCode reads skills from folders. These ways work for one project (checked with OpenCode 2.4.3):

- Run `python3 ~/gpx-plugins/install.py` in the project folder. OpenCode reads `.agents/skills`, `.claude/skills` and `.opencode/skills` in the project. It shows a skill that is in more than one of these folders only once.
- Or add the skill folder of the clone to `opencode.json` in the project:

  ```json
  { "skills": { "paths": ["<path-to-gpx-plugins>/plugins/gamepix-unity-tools/skills"] } }
  ```

For all projects, run `python3 ~/gpx-plugins/install.py --global`. OpenCode reads `~/.claude/skills` and `~/.config/opencode/skills`.

### Agents without skill support

Tell the agent: "Read `<repository>/plugins/gamepix-unity-tools/skills/gamepix-unity/SKILL.md` and follow it."

## Usage

Ask the agent, for example:

- "Build this Unity project for GamePix."
- "Install the GamePix plugin in `~/games/my-game`."
- "Check if the GamePix plugin is up to date."

## Add a game engine

1. Copy the folder `plugins/gamepix-unity-tools/` to `plugins/gamepix-<engine>-tools/`.
2. In the new folder, set `name`, `description` and `version` in `.claude-plugin/plugin.json` and `.codex-plugin/plugin.json`.
3. Replace the skill with `skills/gamepix-<engine>/SKILL.md`. Set `name` to the folder name. In `description`, name the engine and say "Not for other game engines".
4. Put the engine rules in `references/` and the helper scripts in `scripts/` of the skill folder. Each plugin must work alone.
5. Add the plugin to the three marketplace files: `.claude-plugin/marketplace.json`, `.agents/plugins/marketplace.json` (Codex) and `.github/plugin/marketplace.json` (Copilot CLI).
6. Add a row to the "Plugins" table.

The installer `install.py` finds new skills automatically.

When you change a plugin, increase `version` in both of its `plugin.json` files. Agents use the version to detect an update.

## Tests

```sh
python3 -m unittest discover -s tests -v
GPX_NETWORK_TESTS=1 python3 -m unittest tests.test_gpx_unity.GamepixServerTest -v   # calls the GamePix servers
```

GitHub Actions runs the tests on Windows, macOS and Linux with Python 3.8 (3.10 on Linux) and the latest Python 3. It also calls the GamePix servers, and validates the manifests with `claude plugin validate`. The tests run on each push and every Monday. The weekly run shows changes on the GamePix servers.
