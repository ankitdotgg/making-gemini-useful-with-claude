> Retired: this describes the old MCP bridge. Use the current route instead: [antigravity-acp.md](antigravity-acp.md).

# Troubleshooting

## "Gemini CLI not found"

Run `which gemini`. Update `GEMINI_PATH` in `server.py`.

## Claude doesn't show the Gemini tool

1. Use absolute python3 path in config (run `which python3`).
2. Verify config JSON is valid: `python3 -c "import json; json.load(open('...')); print('OK')"`
3. Cmd+Q Claude Desktop and reopen.

## "SyntaxError: Invalid regular expression flags"

Gemini CLI needs Node 20+. The server already prepends `/opt/homebrew/bin` to PATH on macOS. Check `node --version`.

## Auth expired

Run `gemini`, sign in again, Ctrl+C to exit.

## "No module named 'mcp'"

Install for the exact Python in your Claude config:

```bash
/full/path/to/python3 -m pip install mcp
```

## Timeouts on large tasks

Edit `server.py`, increase `TIMEOUT_SECONDS` (default: 300).

## Windows: prompt truncation

Already fixed in v2.1.0. Prompts are passed via stdin on Windows to bypass `cmd.exe` parsing.
