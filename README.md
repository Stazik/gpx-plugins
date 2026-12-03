# gpx-plugins

GamePix skills for AI coding agents. The skills use the open [Agent Skills](https://agentskills.io) format: a folder with a `SKILL.md` file. Claude Code, Codex, OpenCode, Gemini CLI and other agents with skill support can use them.

## Skills

One skill for each game engine:

| Skill | Engine | What it does |
| --- | --- | --- |
| [`gamepix-unity`](skills/gamepix-unity/SKILL.md) | Unity, Tuanjie | Checks if the GamePix Unity plugin is in the project. Installs the plugin if it is missing and updates it if it is outdated. Builds the GamePix WebGL package (`.gpx`) in batch mode and checks the result. |

Requirements for `gamepix-unity`:

- Python 3.8 or later. The helper script uses only the standard library.
- The Unity Editor version of the project, with WebGL Build Support. The script finds editors in the default Unity Hub folder. For other locations, the agent asks for the path.

## Install

### As a plugin

The repository is a plugin for the agents below. Each agent reads its own manifest, and all manifests point at the same `skills/` folder.

| Agent | Install | Update | Remove |
| --- | --- | --- | --- |
| Claude Code | `claude plugin marketplace add Stazik/gpx-plugins`<br>`claude plugin install gamepix@gpx-plugins` | `claude plugin marketplace update gpx-plugins` | `claude plugin uninstall gamepix` |
| Codex | `codex plugin marketplace add Stazik/gpx-plugins`<br>`codex plugin add gamepix@gpx-plugins` | `codex plugin marketplace upgrade gpx-plugins` | `codex plugin remove gamepix` |
| GitHub Copilot CLI | `copilot plugin marketplace add Stazik/gpx-plugins`<br>`copilot plugin install gamepix@gpx-plugins` | | `copilot plugin uninstall gamepix` |
| Gemini CLI | `gemini extensions install https://github.com/Stazik/gpx-plugins` | `gemini extensions update gamepix` | `gemini extensions uninstall gamepix` |
| Qwen Code | `qwen extensions install Stazik/gpx-plugins` | | |
| Devin CLI | `devin plugins install Stazik/gpx-plugins` | | `devin plugins remove gamepix` |
| Goose | `goose plugin install https://github.com/Stazik/gpx-plugins.git` | | |
| Antigravity CLI | `agy plugin install https://github.com/Stazik/gpx-plugins` | | |

In Claude Code, you can also type the same commands as `/plugin marketplace add ...` and `/plugin install ...` in the prompt.

### As skills

Use this way for OpenCode and other agents that read `SKILL.md` folders but have no plugin for this repository. Python 3.8 or later is necessary.

```sh
git clone https://github.com/Stazik/gpx-plugins.git
cd gpx-plugins
python3 install.py --project <path-to-game>   # only this project
python3 install.py --global                   # all projects of the current user
```

| Option | Meaning |
| --- | --- |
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

The [skills CLI](https://skills.sh) also works, if Node.js is available: `npx skills add Stazik/gpx-plugins`.

### Agents without skill support

Tell the agent: "Read `<repository>/skills/gamepix-unity/SKILL.md` and follow it."

## Usage

Ask the agent, for example:

- "Build this Unity project for GamePix."
- "Install the GamePix plugin in `~/games/my-game`."
- "Check if the GamePix plugin is up to date."

## Add a game engine

1. Add the folder `skills/gamepix-<engine>/` with a `SKILL.md` file. Set `name` to the folder name.
2. In `description`, name the engine and say "Not for other game engines". The agent uses the description to select the skill for the project.
3. Put the engine rules in `references/` and the helper scripts in `scripts/` of the same folder. Each skill must work alone, because users can install one skill only.
4. Add a row to the "Skills" table.

The plugins and the installer find new skill folders automatically. Do not change the manifests. When you release a new version, change `version` in all manifests: `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, `.github/plugin/plugin.json`, `.devin-plugin/plugin.json` and `gemini-extension.json`.
