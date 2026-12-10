<!-- Making Gemini Useful with Claude - by Ankit Dwivedi (github.com/ankitdotgg) -->

# Making Gemini Useful with Claude

<p align="center">
  <img src="assets/banner.svg" alt="Making Gemini Useful with Claude - Antigravity over ACP" width="100%"/>
</p>

Run Gemini's large context next to Claude, through Google's own ACP server, on your personal sign-in. Gemini reads the big input, Claude works on the short result.

The original MCP bridge in this repo (`server.py`) is retired. It ran `gemini -p` headless, and Google now suspends accounts for headless or third-party use of a personal Gemini or Antigravity sign-in. Google allows one appeal. The old front page is kept at [docs/legacy-mcp-bridge.md](docs/legacy-mcp-bridge.md).

```mermaid
flowchart TD
    U["You"]
    C["ACP client (T3 Code, Zed, ...)"]
    A["agy acp (Antigravity CLI)"]
    G["Google, your personal sign-in"]

    U -- "prompt" --> C
    C -- "ACP over stdio" --> A
    A -- "OAuth, handled by agy" --> G
    G -. "response" .-> A
    A -. "result" .-> C
    C -. "answer" .-> U
```

## Quick start

Install the Antigravity CLI from Google's own installer:

```bash
# macOS and Linux
curl -fsSL https://antigravity.google/cli/install.sh | bash

# Windows PowerShell
irm https://antigravity.google/cli/install.ps1 | iex
```

Check it and sign in once:

```bash
agy --version
agy acp --login
```

`agy acp --login` opens a browser, finishes the sign-in and exits.

Then add Antigravity to an ACP client.

**T3 Code.** Settings, then Providers. Enable Antigravity. Set the auth method to Personal Google account (`oauth-personal`), leave the GCP project and location empty, leave the binary path empty if `agy` is on your `PATH`. Start a thread with the Antigravity provider.

**Zed.** Add this to `settings.json`, then open the Agent panel and start a thread with Antigravity:

```json
{
  "agent_servers": {
    "Antigravity": {
      "type": "custom",
      "command": "agy",
      "args": ["acp"]
    }
  }
}
```

**Any other ACP client.** Command `agy`, args `["acp"]`. Use the full path from `which agy` if the client does not inherit your shell `PATH`.

Flags, per-client detail and troubleshooting: [docs/antigravity-acp.md](docs/antigravity-acp.md).

## The working pattern

Let Gemini read the large input and write a short extract to a file. Then let Claude work on the extract.

1. In an Antigravity session: "Read ~/my-project and write the 5 most complex files, with one paragraph each, to /tmp/extract.md."
2. In your Claude session: "Read /tmp/extract.md and tell me which file to refactor first."

Claude reads a few thousand tokens instead of the whole project.

## Old route and new route

| | MCP bridge (`server.py`) | ACP route |
|---|---|---|
| Who calls Google | A Python wrapper around `gemini -p` | `agy acp`, Google's own binary |
| Mode | Headless print mode | Interactive agent session in a client |
| Sign-in | Shared with whatever runs the script | Personal OAuth, used by `agy` only |
| Claude in the loop | Claude calls Gemini as an MCP tool | Antigravity runs as its own session next to Claude |
| Status | Retired, suspension risk | Supported |

## Rules to stay safe

1. Use `agy acp` only. Do not run `agy -p` or `gemini -p` from scripts, cron jobs or other agents.
2. Keep your sign-in out of proxies, shared servers and any tool that lets other apps or people use it.
3. One person, one account, one machine you control.
4. If your account gets suspended, stop all automation on it before you appeal. Google allows one appeal.

## FAQ

**Can Claude still call Gemini as a tool mid-turn?**
No. You run Antigravity as its own session. In T3 Code, Claude can hand work to that session through T3's delegation, so Claude orchestrates and Antigravity does the reading.

**What happened to `server.py`?**
It stays in the repo at its original path, unmaintained, so old links and forks still resolve. Do not set it up. The old front page is at [docs/legacy-mcp-bridge.md](docs/legacy-mcp-bridge.md).

**Do I still save Claude tokens?**
Yes, if you keep the extract step. The saving comes from Claude reading a short file instead of the whole input, and that works the same whether Gemini is a tool or a separate session. The hand-off is now manual.

**Which ACP clients work?**
Any client that can start a local ACP server over stdio. T3 Code and Zed are covered above. For others, point them at `agy` with args `["acp"]`.

**Can I use this on a work Google account?**
Not covered here. These notes assume one personal account used by one person on one machine.

## Docs

| Topic | Link |
|---|---|
| Antigravity over ACP (current route) | [docs/antigravity-acp.md](docs/antigravity-acp.md) |
| Legacy MCP bridge (retired) | [docs/legacy-mcp-bridge.md](docs/legacy-mcp-bridge.md) |
| How it works, legacy bridge | [docs/how-it-works.md](docs/how-it-works.md) |
| Slash commands, legacy bridge | [docs/slash-commands.md](docs/slash-commands.md) |
| Troubleshooting, legacy bridge | [docs/troubleshooting.md](docs/troubleshooting.md) |
| Usage examples, legacy bridge | [examples/usage.md](examples/usage.md) |
| Contributing | [CONTRIBUTING.md](CONTRIBUTING.md) |
| Security policy | [SECURITY.md](SECURITY.md) |

## Contributors

| Who | What |
|---|---|
| [@ankitdotgg](https://github.com/ankitdotgg) | Author, architecture, bridge, docs |
| [@Angrycomik](https://github.com/Angrycomik) | Windows compatibility fix ([#1](https://github.com/ankitdotgg/making-gemini-useful-with-claude/pull/1)) |

Thank you [@Angrycomik](https://github.com/Angrycomik) for the Windows fix: stdin prompt passing and cwd context isolation. First contributor, first PR, shipped same day.

MIT License · Built by [Ankit Dwivedi](https://ankitdwivedi.com)

<!-- github.com/ankitdotgg - ankitdwivedi.com -->
