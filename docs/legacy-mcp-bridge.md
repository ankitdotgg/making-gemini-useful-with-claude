<!-- Making Gemini Useful with Claude - by Ankit Dwivedi (github.com/ankitdotgg) -->

# Legacy MCP bridge (retired, do not use)

> [!WARNING]
> This route is retired. Do not set it up.
> Google suspends accounts for headless or third-party use of a personal Gemini or Antigravity sign-in (`gemini -p`, `agy -p`, proxies, bridges like `server.py`). Google allows one appeal.
> Use [Antigravity over ACP](antigravity-acp.md) instead.

This page keeps the old front page for reference, so old links and forks still make sense. `server.py` stays in the repo at its original path. It is unmaintained.

The numbers below (token savings, setup time, cost) were never measured. Treat them as the author's estimates at the time of writing, not as results.

---

## What it was

An MCP tool server that let Claude Desktop and Claude Code call `gemini -p` as a subprocess. Claude sent a short instruction, Gemini read the large input in its own context, and Claude got a short answer back.

```mermaid
flowchart TD
    U["You"]
    C["Claude (orchestrator)"]
    M["MCP bridge (Python)"]
    G["Gemini CLI"]
    A["Google AI"]

    U -- "prompt" --> C
    C -- "tool call" --> M
    M -- "subprocess" --> G
    G -- "OAuth" --> A

    A -. "response" .-> G
    G -. "result" .-> M
    M -. "answer" .-> C
    C -. "response" .-> U
```

---

## Old quick start

```bash
brew install gemini-cli            # or: npm install -g @google/gemini-cli
gemini                             # sign in with Google, then Ctrl+C
python3 -m pip install mcp
mkdir -p ~/gemini-mcp && curl -o ~/gemini-mcp/server.py \
  https://raw.githubusercontent.com/ankitdotgg/making-gemini-useful-with-claude/main/server.py
```

Added to `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
"gemini": {
  "command": "python3",
  "args": ["/Users/YOUR_USERNAME/gemini-mcp/server.py"],
  "env": {}
}
```

Then restart Claude Desktop (Cmd+Q, reopen) and test with: *"Use Gemini Flash to tell me a fun fact."*

Use `which python3` for the absolute path. Replace `YOUR_USERNAME`.

---

## Old usage

| You say | What happens |
|---|---|
| "Use Gemini to explain X" | Auto model |
| "Ask Gemini Pro to review this code" | Deep reasoning |
| "Use Gemini Flash to summarize this" | Fast |

### File delegation

> "Use Gemini Pro to read ~/my-project and list the 5 most complex files."

Claude sent about 50 tokens. Gemini read the project in its own context.

## Old model aliases

| Alias | Best for |
|---|---|
| `auto` | Let Gemini decide |
| `pro` | Code review, complex analysis |
| `flash` | Summaries, research |
| `flash-lite` | Quick facts |

---

## Old FAQ

**Gemini misses context that Opus would catch?**
Do not ask Gemini to judge, ask it to extract. Gemini reads 500k and returns 3k of relevant code, then Opus reviews those 3k. Opus on focused input beats Opus on unfocused input.

**Can I use Haiku agents?**
Yes. Haiku spawns, calls Gemini, gets a short summary back. Cheapest Claude-side spend possible.

**Slow Gemini CLI startup?**
Roughly 4 to 8 seconds cold start. It does not matter for 15 to 30 second tasks.

**Can this create images?**
No. Headless mode returned text only.

**Is this a Google ToS violation?**
Treat it as one. When this repo was written, `-p` was treated as fine for programmatic use. That changed: headless and third-party use of a personal sign-in has led to account suspensions. Use [Antigravity over ACP](antigravity-acp.md) instead.

**Why not just use shorter prompts?**
Do both. The author's estimate at the time: short prompts cut output about 3x, the bridge cut input about 2000x.

---

## Related retired docs

| Topic | Link |
|---|---|
| How it works (technical) | [how-it-works.md](how-it-works.md) |
| Slash commands (Claude Code) | [slash-commands.md](slash-commands.md) |
| Troubleshooting | [troubleshooting.md](troubleshooting.md) |
| Usage examples | [../examples/usage.md](../examples/usage.md) |

MIT License · Built by [Ankit Dwivedi](https://ankitdwivedi.com)

<!-- github.com/ankitdotgg - ankitdwivedi.com -->
