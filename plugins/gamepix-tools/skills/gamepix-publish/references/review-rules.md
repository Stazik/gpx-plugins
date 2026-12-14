# GamePix review rules

Source: the GamePix Game Submission Guidelines, https://partners.gamepix.com/guidelines/submission (read on 2026-12-14). If this file and the page disagree, the page wins. Read the page again when a review rejects a game for a reason that is not here.

Limits of the listing fields and images (lengths, sizes, formats, number of tags) are in the descriptions of the GamePix MCP tools. Read them there.

## Ads and audio

- Music and sound effects pause while an ad plays and resume after the ad. The GamePix SDK can do this.
- The game pauses while an ad plays.
- Interstitial ads only between levels, never during gameplay. No ads on a timer. Never more than one ad at the same time. Not so often that the game suffers.
- Rewarded ads: before the ad, the game tells the player what to do and what reward they get. Icons are allowed if they are easy to understand. The player can always skip or close a rewarded ad.
- Audio stops automatically on an incoming phone call, when the browser is paused, or when the user starts a call.

## External content and links

- No external links of any kind: no "More Games" buttons, social media SDKs, visual links, privacy policy links, "Rate Us" buttons, or logos with a readable URL.
- Resources load from relative paths (for example `<script src="js/game.js"></script>`).
- No external analytics (Google Analytics, Universal Analytics, Tag Manager).
- No external ads. Ads only through the GamePix APIs.
- No third-party SDKs. Allowed: the GamePix SDK and the Xsolla SDKs (Xsolla Login, Pay Station, Xsolla ID). A game without any SDK is also allowed.

## Display

- The game resizes to fit the iframe. Test it at least in a 640x480 iframe.
- A loading screen during the first load. The GamePix Unity plugin adds one automatically.
- No quit (X) button in the main menu.
- No system pop-ups.
- Unity: remove the default Unity WebGL frame.

## Content

- No malicious code.
- No explicit or suggestive content.
- No religious symbols or religious content, in the game and in its assets.
- The developer owns or has licensed all code, images and assets (trademarks, copyright, image rights). A template is allowed only if its code and assets are licensed for this use.
- Only complete games. Drafts and demos are not approved.
- A game that is already in the GamePix catalog may not be approved.

## Listing

- The game name is the same in the namespace and everywhere it is shown. The title in the description matches the game title.
- The icon and the cover represent the game and are of good quality. The cover shows the game title. On the icon, the title is optional. A title on either matches the game title.
- The description matches the game and gives clear information: theme, mission, characters, how to play.
- "Allow Distribution" on: the game is also distributed on third-party sites. Off: only on gamepix.com. This is the user's choice, not a review rule.

## Language

- The game shows the user's system language if it supports it. Otherwise it starts in English.

## Multiplayer (only for online multiplayer with GamePix invites)

- The game calls `updateRoom()` on every room change and `leftRoom()` when the player leaves.
- The dashboard declares "SDK integration" and "Multiplayer SDK integration".
- A player who opens an invite link (`inviteParams`) goes to the inviter's room.
- The backend checks that the room exists and is not full, and the game handles a room that is gone or full.
- Guests who are not logged in can play and use invite links.

## Recommended practices (not listed as review rules)

- No "Rotate your device" prompt: the game is playable in both orientations, and the canvas is always centred. The page gives this as a best practice, not as a review rule. For a game with one orientation only, set `orientation` in the draft.
- `<meta name="viewport" content="... user-scalable=no ...">`.
- `touch-action: none` (and `-ms-touch-action: none`) on the body.
- Screen size from `window.innerWidth` and `window.innerHeight`. Detect rotation with the `resize` event.
- Pause and resume on `visibilitychange`, not when the user clicks outside the iframe.

## How to check

- With the build files: search `index.html` and the scripts for `href="http`, `window.open`, `alert(`, `confirm(`, `prompt(`, `googletagmanager`, `google-analytics`, `gtag(`, `adsbygoogle`, and `https://` hosts. Read each match and decide.
- With a browser you can control: open the build in a 640x480 iframe, in both orientations. Check that nothing is cut and that a loading screen shows.
- Without files or a browser: ask the user short yes/no questions about the rules above, in one message.
