> Retired: this describes the old MCP bridge. Use the current route instead: [antigravity-acp.md](antigravity-acp.md).

# How It Works (Technical)

The MCP server (`server.py`) is a [FastMCP](https://gofastmcp.com) tool server (~200 lines of Python) that:

1. Receives JSON-RPC `tools/call` requests from Claude via stdio
2. Wraps every prompt with a terse-output preamble (structured responses, no filler)
3. Spawns `gemini` as a subprocess: `-p` (headless), `-m` (model), `--output-format json`
4. Prepends `/opt/homebrew/bin` to subprocess PATH (fixes Node version issues on macOS GUI apps)
5. On Windows, passes prompts via stdin to bypass `cmd.exe` newline truncation
6. Uses `tempfile.gettempdir()` as default cwd to avoid loading unrelated Gemini project context
7. Parses Gemini's JSON response, extracts the answer and token stats
8. Returns the result to Claude via stdout

No external services. No API keys. No cloud dependencies beyond your existing Google account.

## Repo Structure

```
├── server.py              ← MCP bridge (~200 lines)
├── commands/              ← Claude Code slash commands
│   ├── gemini.md          ← /gemini - general delegation
│   ├── gemini-review.md   ← /gemini-review - deep code review
│   ├── gemini-research.md ← /gemini-research - research + synthesis
│   ├── gemini-summarize.md← /gemini-summarize - file/folder summary
│   └── gemini-explain.md  ← /gemini-explain - codebase onboarding
├── examples/
│   ├── claude-desktop-config.json
│   └── usage.md           ← Usage patterns
├── docs/
│   ├── how-it-works.md    ← This file
│   └── troubleshooting.md
├── assets/
│   └── banner.svg
├── CODE_OF_CONDUCT.md
├── CONTRIBUTING.md
├── SECURITY.md
├── LICENSE
└── README.md
```
