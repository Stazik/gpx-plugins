# gpx-plugins

GamePix plugin for AI coding agents. One plugin, `gamepix-tools`, contains a build skill for each game engine and one publish skill for all games. The skills use the open [Agent Skills](https://agentskills.io) format: a folder with a `SKILL.md` file.

## Skills

| Skill | Engine | What it does |
| --- | --- | --- |
| [`gamepix-unity-build`](plugins/gamepix-tools/skills/gamepix-unity-build/SKILL.md) | Unity, Tuanjie | Checks if the GamePix Unity plugin is in the project. Installs the plugin if it is missing and updates it if it is outdated. Builds the GamePix WebGL package (`.gpx`) in batch mode and checks the result. |
| [`gamepix-publish`](plugins/gamepix-tools/skills/gamepix-publish/SKILL.md) | Any | Checks the game and the listing against the GamePix review rules. Creates the game on GamePix, uploads the icon, cover and build, and submits it for review. Uses the GamePix tools of the Xsolla MCP server. |

Requirements for `gamepix-unity-build`:

- Python 3.8 or later. The helper script uses only the standard library.
- The Unity Editor version of the project, with WebGL Build Support. The script finds editors in the default Unity Hub folder. For other locations, the agent asks for the path.

Requirements for `gamepix-publish`:

- A GamePix developer account. If you have none, the agent gives you the registration link during the first sign-in.
- The Xsolla MCP server `https://api-mcp.xsolla.com/mcp/gamepix`. The plugin adds it in Claude Code, Codex, GitHub Copilot CLI and OpenCode. For other agents, see [Connect the GamePix MCP server](#connect-the-gamepix-mcp-server). You sign in with your Xsolla account. No token is stored in the project.

## Install

Install `gamepix-tools` as a plugin of your agent. One command installs the skills and connects the GamePix MCP server for all your projects. The repository is a plugin marketplace with the name `gamepix`. The plugin name is `<plugin>@<marketplace>`.

| Agent | Install | Update | Remove |
| --- | --- | --- | --- |
| Claude Code | `claude plugin marketplace add Stazik/gpx-plugins`<br>`claude plugin install gamepix-tools@gamepix` | `claude plugin marketplace update gamepix` | `claude plugin uninstall gamepix-tools@gamepix` |
| Codex | `codex plugin marketplace add Stazik/gpx-plugins`<br>`codex plugin add gamepix-tools@gamepix` | `codex plugin marketplace upgrade gamepix` | `codex plugin remove gamepix-tools@gamepix` |
| GitHub Copilot CLI | `copilot plugin marketplace add Stazik/gpx-plugins`<br>`copilot plugin install gamepix-tools@gamepix` | | `copilot plugin uninstall gamepix-tools` |
| OpenCode 2 | `opencode plugin add github:Stazik/gpx-plugins` | `opencode plugin update github:Stazik/gpx-plugins` | `opencode plugin remove github:Stazik/gpx-plugins` |

Start a new session after the install. Then sign in to the GamePix MCP server when the agent asks. In OpenCode, run `opencode mcp auth gamepix`.

In Claude Code, you can also type the same commands as `/plugin marketplace add ...` and `/plugin install ...` in the prompt.

### For one project only

Install the plugin for all projects (see above) when you can. Use these ways only to limit the plugin to one project:

- Claude Code: run `claude plugin marketplace add Stazik/gpx-plugins --scope project` and `claude plugin install gamepix-tools@gamepix --scope project` in the project folder. The commands write `.claude/settings.json`. Commit this file: Claude Code then offers the plugin to each person who opens the project. Use `--scope local` instead to keep the setting only on your computer (`.claude/settings.local.json`, not committed).
- OpenCode: add the plugin to `opencode.json` in the project: `{ "plugins": ["github:Stazik/gpx-plugins"] }`.
- Codex has no project scope for plugins. Use `install.py` (see below).

### Other agents

Use this way only for Gemini CLI and other agents that read `SKILL.md` folders but cannot install this plugin. Python 3.8 or later is necessary. On Windows, use `py` instead of `python3`.

```sh
git clone https://github.com/Stazik/gpx-plugins.git ~/gpx-plugins
python3 ~/gpx-plugins/install.py --global                         # all projects of the current user
cd <path-to-game> && python3 ~/gpx-plugins/install.py --agents gemini   # only this project
```

Without `--global`, the installer installs into the current folder. To select another project folder, use `--project <path>`. The installer stops if the project folder is inside the `gpx-plugins` repository. The installer does not connect the MCP server: see [Connect the GamePix MCP server](#connect-the-gamepix-mcp-server).

| Option | Meaning |
| --- | --- |
| `--global` | Install for all projects of the current user. |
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

### Agents without skill support

Tell the agent: "Read `<repository>/plugins/gamepix-tools/skills/gamepix-unity-build/SKILL.md` and follow it." For publishing, use `skills/gamepix-publish/SKILL.md` in the same folder.

### Connect the GamePix MCP server

`gamepix-publish` needs the MCP server. The plugin adds it in Claude Code, Codex, GitHub Copilot CLI and OpenCode. If you installed the skills with `install.py`, or use another agent, connect the server once. The table with the commands for Claude Code, Codex, OpenCode, Gemini CLI, GitHub Copilot CLI, Cursor, VS Code and claude.ai is in [`connect.md`](plugins/gamepix-tools/skills/gamepix-publish/references/connect.md). For example, Gemini CLI:

```sh
gemini mcp add --transport http gamepix https://api-mcp.xsolla.com/mcp/gamepix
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

1. Add the skill folder `plugins/gamepix-tools/skills/gamepix-<engine>-build/` with a `SKILL.md`. Set `name` to the folder name. In `description`, name the engine and say "Not for other game engines".
2. Put the engine rules in `references/` and the helper scripts in `scripts/` of the skill folder.
3. At the end of the procedure, point to the `gamepix-publish` skill for publishing, as `gamepix-unity-build` does.
4. Add the engine to the plugin `description` in `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, `package.json` (OpenCode) and the three marketplace files: `.claude-plugin/marketplace.json`, `.agents/plugins/marketplace.json` (Codex) and `.github/plugin/marketplace.json` (Copilot CLI).
5. Add a row to the "Skills" table.

The installer `install.py` finds new skills automatically.

When you change the plugin, increase `version` in both `plugin.json` files and in `package.json`. Agents use the version to detect an update.

## Tests

```sh
python3 -m unittest discover -s tests -v
GPX_NETWORK_TESTS=1 python3 -m unittest tests.test_gpx_unity.GamepixServerTest -v   # calls the GamePix servers
```

GitHub Actions runs the tests on Windows, macOS and Linux with Python 3.8 (3.10 on Linux) and the latest Python 3. It also calls the GamePix servers, and validates the manifests with `claude plugin validate`. The tests run on each push and every Monday. The weekly run shows changes on the GamePix servers.
