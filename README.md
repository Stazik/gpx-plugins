# gpx-plugins

Skills for AI coding agents that work with GamePix.

## Skills

| Skill | What it does |
| --- | --- |
| [`gamepix-unity-build`](skills/gamepix-unity-build/SKILL.md) | Checks if the GamePix Unity plugin is in a Unity project. Installs the plugin if it is missing and updates it if it is outdated. Builds the GamePix WebGL package (`.gpx`) in batch mode and checks the result. |

The skill follows the GamePix build rules in [`references/GamePix.md`](skills/gamepix-unity-build/references/GamePix.md). It uses the helper script [`scripts/gpx_unity.py`](skills/gamepix-unity-build/scripts/gpx_unity.py) for the version check, the download, the build and the result check.

Requirements:

- Python 3.8 or later. The script uses only the standard library.
- The Unity Editor version of the project, with WebGL Build Support. The script finds editors in the default Unity Hub folder. For other locations, the agent asks for the path.

## Install

### Claude Code

```text
/plugin marketplace add Stazik/gpx-plugins
/plugin install gamepix@gpx-plugins
```

To update: `/plugin marketplace update gpx-plugins`.

### Other agents

Clone the repository once. Then link the skill folder into the skills folder of each agent:

```sh
git clone https://github.com/Stazik/gpx-plugins.git ~/gpx-plugins
SKILL=~/gpx-plugins/skills/gamepix-unity-build

mkdir -p ~/.codex/skills && ln -s "$SKILL" ~/.codex/skills/          # Codex
mkdir -p ~/.config/opencode/skills && ln -s "$SKILL" ~/.config/opencode/skills/ # OpenCode
mkdir -p ~/.gemini/skills && ln -s "$SKILL" ~/.gemini/skills/        # Gemini CLI
mkdir -p ~/.claude/skills && ln -s "$SKILL" ~/.claude/skills/        # Claude Code without the plugin
```

To update: `git -C ~/gpx-plugins pull`.

On Windows, copy the folder instead of a link, or use `mklink /J`.

An agent without skill support can use the skill too. Tell it: "Read `~/gpx-plugins/skills/gamepix-unity-build/SKILL.md` and follow it."

## Usage

Ask the agent, for example:

- "Build this Unity project for GamePix."
- "Install the GamePix plugin in `~/games/my-game`."
- "Check if the GamePix plugin is up to date."
