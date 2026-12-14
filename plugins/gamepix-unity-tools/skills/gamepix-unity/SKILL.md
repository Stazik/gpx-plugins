---
name: gamepix-unity
description: GamePix for Unity and Tuanjie engine projects. Install or update the GamePix Unity plugin, build the GamePix WebGL package (.gpx) in batch mode, and check the build result. Use when the user asks to add or update the GamePix plugin, check its version, or build, export or package a Unity or Tuanjie game for GamePix. Not for other game engines.
---

# GamePix for Unity

`references/GamePix.md` holds the GamePix build rules. Read it completely before you start. Follow its order and its rules. This file adds two things:

1. Install the plugin if it is missing.
2. Use `scripts/gpx_unity.py` for the mechanical steps.

If the project contains `Assets/Plugins/GamePix/GamePix.md` and it differs from `references/GamePix.md`, follow the project copy. It belongs to the installed plugin version.

## The helper script

The script is in the `scripts` folder next to this file. It needs Python 3.8 or later and no packages. Every command prints JSON and exits with a non-zero code on failure.

| Command | What it does |
| --- | --- |
| `python3 <skill-dir>/scripts/gpx_unity.py info <project>` | Reads the Unity version, the plugin version (`null` if missing), the web screen size, and whether the Editor has the project open. |
| `... check <project>` | Sends the GamePix version check. Returns `lastVersion` and `url`. If the plugin is missing, `url` is the plugin for this Unity version. |
| `... install <project> [--url <url> \| --zip <path>]` | Downloads, validates and installs the plugin, as in "Update the plugin" of GamePix.md. Without `--url` or `--zip`, it uses the `url` from the version check. |
| `... build <project> --mode build\|compressed\|default [--unity <path>] [--log <path>]` | Runs the Unity batch-mode build and checks the result. |
| `... verify <project>` | Checks `html5` for a `.gpx` file and the required files, without a build. |

On Windows, use `python` or `py` if `python3` is not available. If Python is not available, do the same steps by hand as GamePix.md describes.

## Procedure

1. Do "Before you start" of GamePix.md. Use `info` for the screen size. If `editorOpen` is `true`, ask the user to close the Unity Editor.
2. Install or update the plugin:
   - If `pluginVersion` is `null`, tell the user that the plugin is missing. Then run `install`. The user asked for a GamePix build, so do not ask again.
   - Otherwise, run `check` and follow "Check the plugin version" of GamePix.md. If the user confirms the update, run `install`.
   - If `check` returns `checkFailed` and the plugin is missing, ask the user to download the plugin from `https://partners.gamepix.com/sdk/doc/unity-plugin`. Then run `install --zip <path>`.
   - After `install`, run `check` again. Report the result.
3. Do "Choose the build mode" of GamePix.md. Run each mode with `build --mode <mode>`:
   - `build` → `GamePix.Editor.BuildWindow.Build`
   - `compressed` → `GamePix.Editor.BuildWindow.CompressedResourceBuild`
   - `default` → `GamePix.Editor.BuildWindow.DefaultResourceBuild`
4. Read the `build` result:
   - `succeeded: true` → Unity exited with code `0`, `html5` has a new `.gpx` file, and all required files are present and not empty.
   - `unsupportedUnity: true` or a non-empty `compileErrors` → do not try another mode. Do what GamePix.md says.
   - Other failures → read the end of the `log` file. Decide if it is a size-limit failure as GamePix.md describes, and select the next mode.
   - If the script cannot find Unity, ask the user for the path to the Unity Editor executable. Then pass it with `--unity`.
5. Report as "Report" of GamePix.md describes.
6. If the user asks to publish the build on GamePix, use the `gamepix-publish` skill with the `.gpx` file from `html5`. If that skill is not installed, tell the user to install the `gamepix-publish-tools` plugin.
