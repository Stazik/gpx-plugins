# Build a GamePix WebGL package

Use the GamePix plugin installed in the Unity project. Do not edit the game's source, assets, Unity settings, or plugin files yourself. Edit them only when a step below tells you to, or when the user asks. Close the Unity Editor before you change project files or run a build.

## Before you start

1. If the project owner requires the original project to stay unchanged, work only in a copy supplied or approved by the owner. If no such copy is available, stop.
2. Get a restore point before any change:
   - If the project is under version control, commit the current state.
   - If a pristine copy of the project exists, use it.
   - Otherwise, offer to set up version control or to copy the project. If the user declines, continue without a restore point.
3. The plugin deletes and recreates `<project-root>/html5` on every build. Do not ask before this deletion.
4. Read `defaultScreenWidthWeb` and `defaultScreenHeightWeb` in `ProjectSettings/ProjectSettings.asset`. GamePix uses them to calculate the aspect ratio of the game. Show the values to the user and ask whether they are correct. If the user gives new values, change only these two fields.
5. Ask whether the user wants to update the Unity packages to recent versions. The GamePix guide recommends it. Update them only if the user confirms.

## Check the plugin version

The batch-mode build skips the plugin's online update check, so do this check yourself:

1. Read `pluginVersion` in `Assets/Plugins/GamePix/Editor/ApplicationInfo.cs` and `m_EditorVersion` in `ProjectSettings/ProjectVersion.txt`.
2. Send a GET request to `https://rt.gamepix.com/unity/plugin/get?unity=<unity-version>&plugin=<plugin-version>`. The response is JSON: `{"lastVersion": <bool>, "url": "<string>"}`.
3. If `lastVersion` is `false`, tell the user that the plugin is outdated, show the `url`, and ask whether to update now. Update only if the user confirms.

In all other cases (`lastVersion` is `true`, the request fails, or the user declines), build with the installed version.

## Update the plugin

If a step below fails, report the problem and build with the installed version.

1. The `url` and every redirect target must start with `https://`, and their host must be `gamepix.com` or end with `.gamepix.com`. Otherwise, do not download it.
2. Download the `.zip` archive from the `url`. If the download fails or the file is not a `.zip` archive, ask the user to download it and give you its path.
3. List the archive entries without extracting them. Every entry must be `Plugins/`, `Plugins/GamePix.meta`, or inside `Plugins/GamePix/`. Reject absolute paths, paths that contain `..`, and symbolic links.
4. Extract the archive into a new empty temporary directory outside the project.
5. Delete `Assets/Plugins/GamePix` and `Assets/Plugins/GamePix.meta`. Do not delete other files or folders.
6. Copy `Plugins/GamePix` and `Plugins/GamePix.meta` (if it exists) with their `.meta` files from the temporary directory into `Assets/Plugins`.
7. Repeat the version check once. If `lastVersion` is still `false`, report it. Then build.

## Choose the build mode

| Method | WebGL texture and sound settings |
| --- | --- |
| `GamePix.Editor.BuildWindow.Build` | Applies the GamePix uncompressed settings. The default mode. |
| `GamePix.Editor.BuildWindow.CompressedResourceBuild` | Applies the GamePix compressed settings. |
| `GamePix.Editor.BuildWindow.DefaultResourceBuild` | Keeps the existing per-asset overrides. Does not change asset files. |

All three methods apply the GamePix WebGL project settings and call `GamePix.Editor.Builder.BuildArchive`. `Build` and `CompressedResourceBuild` also change the WebGL settings in asset files (`.meta` and `.spriteatlas` files) and reimport assets. These changes stay in the project after the build.

If the user requests a specific mode, run only that mode. Otherwise:

1. Prepare for `Build`:
   - Under version control: commit all changes from the steps above, so that you can revert only the asset file changes from `Build`.
   - Without a restore point: warn the user that `Build` changes asset files permanently. Ask the user to choose: run only `DefaultResourceBuild`, or continue with `Build`.
2. Run `Build`.
3. If `Build` fails because of a size limit, run `CompressedResourceBuild`. A size-limit failure names the data file size, the memory size, or an out-of-memory condition in the log or the build report.
4. If `Build` fails for another reason, revert the asset files that `Build` changed (if a restore point exists), then run `DefaultResourceBuild`.
5. If the build from step 3 or step 4 also fails, stop.

Do not try another mode in these cases:

- The log says `This plugin version doesn't support Unity`. Report the error and offer the plugin update.
- The log has compile errors (`error CS`). Report the errors and ask whether to fix them. If the errors appeared after the plugin update and a restore point exists, also offer to restore it.

## Run the build

Use the project's Unity Editor version with WebGL Build Support installed. For every run, use a new log path in an existing directory outside `html5`.

```text
"<path-to-Unity>" -batchmode -quit -projectPath "<project-root>" -buildTarget WebGL -executeMethod <method> -logFile "<absolute-path-outside-html5>/GamePix-build.log"
```

Do not add a build script, call `BuildPipeline.BuildPlayer` directly, or package `.gpx` manually.

## Report

The build succeeded only if all of these are true:

- Unity exits with code `0`.
- `html5` contains a new `.gpx` file.
- `html5` contains these non-empty files: `index.html`, `Build/appinfo.json`, `Build/MethodMap.tsv`, and `Build/libunity-gpx.a` (`Build/libunity-gpx.bc` for Unity versions before 2021.2).

The plugin packs all of `html5` into the `.gpx`, so you do not need to check the files inside the package. A regular ZIP listing shows only the outer entry.

Report:

- the package path and the log path of every run;
- the mode that produced the package, and the error that caused each fallback;
- every failure with its error and log path;
- an outdated plugin or a failed version check.
