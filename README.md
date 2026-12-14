# gpx-plugins

GamePix plugin for AI coding agents. One plugin, `gamepix-tools`, contains a build skill for each game engine and one publish skill for all games. The skills use the open [Agent Skills](https://agentskills.io) format: a folder with a `SKILL.md` file.

## Skills

| Skill | Engine | What it does |
| --- | --- | --- |
| [`gamepix-unity`](plugins/gamepix-tools/skills/gamepix-unity/SKILL.md) | Unity, Tuanjie | Checks if the GamePix Unity plugin is in the project. Installs the plugin if it is missing and updates it if it is outdated. Builds the GamePix WebGL package (`.gpx`) in batch mode and checks the result. |
| [`gamepix-publish`](plugins/gamepix-tools/skills/gamepix-publish/SKILL.md) | Any | Checks the game and the listing against the GamePix review rules. Creates the game on GamePix, uploads the icon, cover and build, and submits it for review. Uses the GamePix tools of the Xsolla MCP server. |

Requirements for `gamepix-unity`:

- Python 3.8 or later. The helper script uses only the standard library.
- The Unity Editor version of the project, with WebGL Build Support. The script finds editors in the default Unity Hub folder. For other locations, the agent asks for the path.

Requirements for `gamepix-publish`:

- A GamePix developer account. If you have none, the agent gives you the registration link during the first sign-in.
- The Xsolla MCP server `https://api-mcp.xsolla.com/mcp/gamepix`. The plugin adds it in Claude Code, Codex and GitHub Copilot CLI. For other agents, see [Connect the GamePix MCP server](#connect-the-gamepix-mcp-server). You sign in with your Xsolla account. No token is stored in the project.

## Install

### As a plugin

The repository is a plugin marketplace with the name `gamepix`. Add the marketplace once, then install `gamepix-tools`. The format is `<plugin>@<marketplace>`.

| Agent | Install | Update | Remove |
| --- | --- | --- | --- |
| Claude Code | `claude plugin marketplace add Stazik/gpx-plugins`<br>`claude plugin install gamepix-tools@gamepix` | `claude plugin marketplace update gamepix` | `claude plugin uninstall gamepix-tools@gamepix` |
| Codex | `codex plugin marketplace add Stazik/gpx-plugins`<br>`codex plugin add gamepix-tools@gamepix` | `codex plugin marketplace upgrade gamepix` | `codex plugin remove gamepix-tools@gamepix` |
| GitHub Copilot CLI | `copilot plugin marketplace add Stazik/gpx-plugins`<br>`copilot plugin install gamepix-tools@gamepix` | | `copilot plugin uninstall gamepix-tools` |

The plugin was `gamepix-unity-tools` before version 2.0.0. If you have it, remove it and install `gamepix-tools`.

In Claude Code, you can also type the same commands as `/plugin marketplace add ...` and `/plugin install ...` in the prompt.

### For one project only

Claude Code can enable the plugin for one project. Run these commands in the project folder:

```sh
claude plugin marketplace add Stazik/gpx-plugins --scope project
claude plugin install gamepix-tools@gamepix --scope project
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

To update: run `git pull`. If you installed with `--copy` or on Windows, run the installer again. Also run it again after an update to version 2.0.0: the skill folder moved from `plugins/gamepix-unity-tools` to `plugins/gamepix-tools`, and the old links no longer work.

### OpenCode

OpenCode plugins are npm packages and install only for the user, so this repository has no OpenCode plugin. OpenCode reads skills from folders. These ways work for one project (checked with OpenCode 2.4.3):

- Run `python3 ~/gpx-plugins/install.py` in the project folder. OpenCode reads `.agents/skills`, `.claude/skills` and `.opencode/skills` in the project. It shows a skill that is in more than one of these folders only once.
- Or add the skill folder of the clone to `opencode.json` in the project:

  ```json
  { "skills": { "paths": ["<path-to-gpx-plugins>/plugins/gamepix-tools/skills"] } }
  ```

For all projects, run `python3 ~/gpx-plugins/install.py --global`. OpenCode reads `~/.claude/skills` and `~/.config/opencode/skills`.

### Agents without skill support

Tell the agent: "Read `<repository>/plugins/gamepix-tools/skills/gamepix-unity/SKILL.md` and follow it." For publishing, use `skills/gamepix-publish/SKILL.md` in the same folder.

### Connect the GamePix MCP server

`gamepix-publish` needs the MCP server. The plugin adds it in Claude Code, Codex and GitHub Copilot CLI. If you installed the skills with `install.py`, or use another agent, connect the server once. The table with the commands for Claude Code, Codex, OpenCode, Gemini CLI, GitHub Copilot CLI, Cursor, VS Code and claude.ai is in [`connect.md`](plugins/gamepix-tools/skills/gamepix-publish/references/connect.md). For example, OpenCode:

```sh
opencode mcp add gamepix --url https://api-mcp.xsolla.com/mcp/gamepix
opencode mcp auth gamepix
```

## Usage

Ask the agent, for example:

- "Build this Unity project for GamePix."
- "Install the GamePix plugin in `~/games/my-game`."
- "Check if the GamePix plugin is up to date."
- "Publish this game on GamePix."
- "Check this game against the GamePix review rules."
- "GamePix rejected my game. Here is the email: ..."

## Add a game engine

1. Add the skill folder `plugins/gamepix-tools/skills/gamepix-<engine>/` with a `SKILL.md`. Set `name` to the folder name. In `description`, name the engine and say "Not for other game engines".
2. Put the engine rules in `references/` and the helper scripts in `scripts/` of the skill folder.
3. At the end of the procedure, point to the `gamepix-publish` skill for publishing, as `gamepix-unity` does.
4. Add the engine to the plugin `description` in `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json` and the three marketplace files: `.claude-plugin/marketplace.json`, `.agents/plugins/marketplace.json` (Codex) and `.github/plugin/marketplace.json` (Copilot CLI).
5. Add a row to the "Skills" table.

The installer `install.py` finds new skills automatically.

When you change the plugin, increase `version` in both `plugin.json` files. Agents use the version to detect an update.

## Tests

```sh
python3 -m unittest discover -s tests -v
GPX_NETWORK_TESTS=1 python3 -m unittest tests.test_gpx_unity.GamepixServerTest -v   # calls the GamePix servers
```

GitHub Actions runs the tests on Windows, macOS and Linux with Python 3.8 (3.10 on Linux) and the latest Python 3. It also calls the GamePix servers, and validates the manifests with `claude plugin validate`. The tests run on each push and every Monday. The weekly run shows changes on the GamePix servers.
