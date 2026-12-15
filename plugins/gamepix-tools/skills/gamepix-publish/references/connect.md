# Connect the GamePix MCP server

Server URL: `https://api-mcp.xsolla.com/mcp/gamepix` (Streamable HTTP). Sign-in is OAuth with the Xsolla account. The server keeps and refreshes the GamePix token. Do not put a token in any file.

The plugin `gamepix-tools` adds the server automatically in Claude Code, Codex, GitHub Copilot CLI and OpenCode 2. For other agents, run the command or add the config below. Then restart the agent and sign in when it asks.

| Agent | Connect | Sign in |
| --- | --- | --- |
| Claude Code | `claude mcp add --transport http gamepix https://api-mcp.xsolla.com/mcp/gamepix` | `/mcp` in the prompt, then select `gamepix` |
| Codex | `codex mcp add gamepix --url https://api-mcp.xsolla.com/mcp/gamepix` | `codex mcp login gamepix` |
| OpenCode | `opencode mcp add gamepix --url https://api-mcp.xsolla.com/mcp/gamepix` (add `--global` for all projects) | `opencode mcp auth gamepix` |
| Gemini CLI | `gemini mcp add --transport http gamepix https://api-mcp.xsolla.com/mcp/gamepix` | `/mcp auth gamepix` in the prompt |
| GitHub Copilot CLI | `/mcp add` in the prompt, type HTTP, URL as above | in the browser when it opens |
| Cursor | `.cursor/mcp.json`: `{"mcpServers": {"gamepix": {"url": "https://api-mcp.xsolla.com/mcp/gamepix"}}}` | Settings → MCP → Connect |
| VS Code (Copilot Chat) | `.vscode/mcp.json`: `{"servers": {"gamepix": {"type": "http", "url": "https://api-mcp.xsolla.com/mcp/gamepix"}}}` | in the browser when it opens |
| claude.ai | Settings → Connectors → Add custom connector, URL as above | in the browser |

Without the server, the agent cannot publish. It can still check the game against `review-rules.md`.
