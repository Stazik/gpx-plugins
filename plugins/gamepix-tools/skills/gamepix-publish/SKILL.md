---
name: gamepix-publish
description: Publish a browser game on GamePix with the GamePix tools of the Xsolla MCP server. Check the game and the listing against the GamePix review rules, create the game, fill the draft, upload the icon, cover and build, submit for review, and fix a rejected review. Use when the user asks to publish, upload, release or submit a game to GamePix, or asks why GamePix rejected it. Works for any game engine. To build a Unity game for GamePix, use the engine skill first.
---

# Publish a game on GamePix

The GamePix tools of the Xsolla MCP server do the work. Their descriptions give the fields and limits: read them, do not guess. This file gives the order, the waits and the two gates. `references/review-rules.md` gives what GamePix review rejects.

Two gates. Do not skip them, also when the user says "go ahead":

1. **No write before the user reads the blocker list** (step 2). No `create_game`, `update_draft` or upload link before that.
2. **No submit while a blocker is open, and no submit without the user's yes** (step 7).

Reason: the title sets the game namespace at `create_game`, and the namespace never changes. A mistake found later can mean a second game.

## 1. Connect and check the account

If the GamePix tools (`get_account`, `create_game` and others) are not available, the MCP server is not connected. Connect it as `references/connect.md` says, then start again.

Call `get_account`:

- Refused with "requires an API key header": the connection has no GamePix sign-in. Tell the user to reconnect the server and sign in. Do not retry.
- `canPublish: false`: show each item of `missing`. If the item is `company`, the user is not registered as a GamePix developer: give them the `url` from the answer. Only the user can register, in the browser. After that, they reconnect the server and you call `get_account` again.

## 2. Blocker list (read only)

Call `list_games` and `list_tags`. For an existing game, call `get_draft`. For a game jam, call `list_jams`.

Check the game and the listing against `references/review-rules.md`: the build folder or `.gpx`/`.zip` file, the title, the description, how to play, the icon and the cover. For a GamePix build made by an engine skill, use its output folder.

Your first message to the user is the blocker list: one line for each failed rule with its fix, or "no blockers found". Also list each rule you could not check. End your turn there. Continue only when every blocker is fixed and the user confirms the items you could not check.

## 3. Reuse or create

- The user already has a game with this title (`list_games`): ask before you change it, because a new approved build replaces the live game. If its status is `archived`, GamePix refuses all changes: tell the user.
- No game with this title: call `create_game` with `title`, `description`, `tags` (the `tagNamespace` values from `list_tags`) and optionally `howToPlay`. Use only a title the user wrote or approved. `create_game` also creates the first draft: do not call `create_draft`.
- A 403 "already exist" on the title: the title is taken. Agree on a new title with the user.
- A new release of a published game (`get_game` shows `hasDraft: false`): call `create_draft`, then `get_draft`.

## 4. Fill the draft

The first `update_draft` sends all of these fields: `howToPlay`, `orientation`, `gameEngine`, `desktopFriendly`, `mobileFriendly`, `allowDistribution` and `sdkIntegration`. Later calls send only the changed fields.

- `desktopFriendly`: `true` when the game is fully playable with mouse or keyboard. Ask the user if you cannot check.
- `sdkIntegration`: `true` only if the build integrates the GamePix SDK (see the GamePix SDK docs, https://partners.gamepix.com/sdk/doc). Read the files to decide. If you cannot read them, ask.
- `mobileFriendly` and `allowDistribution` (GamePix may also publish on partner sites): `true` by default. Tell the user about both once. Set `false` only when the user says so.
- `orientation`: `all`, unless the game works in one orientation only.
- For a new release, also send `releaseChanges` and `releaseNotes` (English).

Then call `get_draft` and compare the tags with the tags you sent. Unknown tags are dropped without an error.

## 5. Icon and cover

Do the icon first, then the cover, one at a time:

1. `get_asset_upload_url`. The link is valid for 5 minutes.
2. HTTP `PUT` of the image bytes to the link, with the same `Content-Type` and no `Authorization` header.
3. After the `PUT`, poll `get_asset_status` with the `requestedAt` from step 1 until `ready`. On `failed`, tell the user the `reason`.

Then check that `get_draft` lists both in `assets`. Upload a missing one again with a new link.

## 6. Build

A draft holds a build or a game URL, not both. Prefer a build.

1. Call `get_draft` and note `version`, `buildStatus` and `buildMessage`.
2. `get_build_upload_url` with `format` (`gpx`, `zip` or `gmpx`). `PUT` the file with `Content-Type: application/<format>` and no `Authorization` header. A `.zip` has `index.html` at its root.
3. Poll `get_draft` every 3 seconds for up to 2 minutes. `ready` counts only with a `version` different from the noted one. On `issue`, show `buildMessage` and ask for a fixed build.
4. Do not upload a second copy while the first is still in processing.

For a game URL instead: `update_draft` with an `https://` `url` that opens the game itself in an iframe (no landing page, no redirect, no `X-Frame-Options` block). The game at the URL must use the GamePix SDK. Setting `url` removes the build.

If you cannot send HTTP requests: write the `curl` upload command to a new file with a random name in the temp folder. On Linux and macOS, make it readable only by the user (mode 600). Do not write the upload link in your messages: give only the file path. Ask the user to run the file, delete it, and tell you only the HTTP status code. The link expires after 5 minutes: if the user is late, get a new link and a new file.

## 7. Final check and submit

Check the draft again against `references/review-rules.md`, mainly the title, texts, tags, icon and cover. Show the result to the user. Tell them once: after the submit, each change needs `cancel_review` and a new submit, and the game leaves the review queue.

Ask if you can submit. On yes, call `submit_for_review` once. A 200 is the full answer: do not send it again. A 422 lists the failing fields: fix them and ask again.

## After the submit

- `get_draft` shows `status`. You can change the draft only in `edit` or `rejected`.
- To change a game in `review`: tell the user that it leaves the review queue, and on yes call `cancel_review`. Then do steps 4 to 7 again.
- A 401 "Unauthorized." or "Unauthorized game state." on a draft write is about the draft state, not the sign-in. Call `get_draft` and read `status`.
- Rejected: ask the user for the reason GamePix gave. Fix the cause, check all rules again, then `update_draft` (also when only the build changed: it moves the draft back to `edit`) and ask about the submit again.
- Deleting a game is not available through these tools.
