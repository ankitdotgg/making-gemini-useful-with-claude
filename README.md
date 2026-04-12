# Making Gemini Useful with Claude

Use Google's Gemini (1M token context, free) directly from the Claude desktop app or Claude Code CLI. Claude orchestrates, Gemini does the heavy lifting. You save Claude usage.

```
You → Claude (orchestrator, cheap model)
       → MCP bridge (Python script on your machine)
         → Gemini CLI (your Google account — free)
           → Response flows back to Claude
```

**Setup time:** ~15 minutes. **Recurring cost:** $0.

---

## The Problem

Claude's context window caps at ~200k tokens. When you need to analyze a large codebase, summarize a 100-page document, or research a topic across many files, Claude has to read all that content — which eats through your usage limits fast.

## The Solution

Gemini has a **1M+ token context window** and is **free** via the Gemini CLI with a personal Google account. This repo provides a tiny MCP bridge (~200 lines of Python) that lets Claude delegate heavy tasks to Gemini.

### The token math

| Scenario | Claude tokens consumed |
|---|---|
| Without bridge — Claude reads 500k tokens of files | ~500,000+ |
| With bridge — Claude sends instruction, Gemini reads files | ~250 |

**~2000x reduction** in Claude usage for the same output.

### How file delegation works

Claude never reads your large files. It passes file **paths** to Gemini, and Gemini reads them inside its own 1M token window:

```
# Claude sends this (~50 tokens):
gemini_prompt(
  prompt="List the 5 most complex files as a table.",
  working_directory="/path/to/my/project",
  model="pro"
)

# Gemini reads the whole project in its own context (free)
# Returns a 5-row table (~200 tokens)
# Claude displays it to you

# Total Claude spend: ~250 tokens instead of ~500,000
```

---

## Quick Start

### 1. Install Gemini CLI

```bash
# macOS (Homebrew)
brew install gemini-cli

# or npm (any platform)
npm install -g @google/gemini-cli
```

### 2. Authenticate

```bash
gemini
# Browser opens → sign in with Google → approve → Ctrl+C to exit
```

### 3. Install Python dependency

```bash
python3 -m pip install mcp
```

### 4. Download the bridge

```bash
mkdir -p ~/gemini-mcp
curl -o ~/gemini-mcp/server.py \
  https://raw.githubusercontent.com/ankitdotgg/making-gemini-useful-with-claude/main/server.py
```

Or clone the whole repo:

```bash
git clone https://github.com/ankitdotgg/making-gemini-useful-with-claude.git ~/gemini-mcp
```

### 5. Configure Claude Desktop

Open `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS) or `~/.config/Claude/claude_desktop_config.json` (Linux).

Add this to the `mcpServers` section:

```json
"gemini": {
  "command": "python3",
  "args": ["/Users/YOUR_USERNAME/gemini-mcp/server.py"],
  "env": {}
}
```

> **Important:** Replace `YOUR_USERNAME` with your actual username. For reliability, use the full Python path from `which python3` instead of just `python3`.

### 6. Restart Claude Desktop

Cmd+Q → wait 3 seconds → reopen.

### 7. Test it

In a new Claude chat:

> "Use the gemini_prompt tool with model=flash and prompt='Reply with one sentence: a fun fact about the moon.'"

If you see Gemini's response — you're done.

---

## Usage

### Say "use Gemini" anywhere in your prompt

| You say | What happens |
|---|---|
| "Use Gemini to explain X" | Auto model (Gemini picks Pro or Flash) |
| "Ask Gemini Pro to review this code" | Deep reasoning model |
| "Use Gemini Flash to summarize this" | Fast model |
| "Use Gemini Flash-Lite for a quick answer" | Fastest model |

### File delegation (the real power)

> "Use Gemini Pro to read my project at ~/my-project and list the 5 most complex files."

Claude sends ~50 tokens. Gemini reads the entire project in its 1M window. You get a compact answer.

### Multi-model workflows

> "Use Gemini to research Next.js vs Remix, then give me your own opinion."

Gemini does the heavy research (free). Claude synthesizes and adds judgment (cheap).

### Claude Code slash command (optional)

Create `~/.claude/commands/gemini.md`:

```markdown
Delegate a task to Gemini using the gemini_prompt MCP tool.

## Instructions
1. Parse the user's request from $ARGUMENTS.
2. Pick model: flash (default), pro (complex), flash-lite (simple).
3. If files involved: set working_directory, pass paths via files parameter.
   NEVER read file content yourself — pass PATHS to Gemini.
4. Call gemini_prompt with appropriate parameters.
5. Present Gemini's response.
```

Then use: `/gemini Summarize the README at ~/my-project`

---

## Models

| Alias | Speed | Best for |
|---|---|---|
| `auto` | Varies | Let Gemini decide (default) |
| `pro` | Slower | Code review, complex analysis, architecture |
| `flash` | Fast | Summaries, research, explanations |
| `flash-lite` | Fastest | Quick facts, simple lookups |

Aliases auto-resolve to Google's current best models. When Google ships new versions, your setup picks them up automatically — no code changes needed.

---

## Rate Limits

| Tier | Requests/day | Models | Cost |
|---|---|---|---|
| Free (personal Google account) | 1,000 | Flash only | $0 |
| Google AI Pro | 1,500 | Pro + Flash | $20/mo |

One user prompt may consume multiple API calls internally. In practice, expect several hundred useful prompts per day.

---

## Troubleshooting

<details>
<summary><b>"Gemini CLI not found"</b></summary>

Find the path: `which gemini`. Edit `server.py` and update `GEMINI_PATH`.
</details>

<details>
<summary><b>Claude doesn't show the Gemini tool</b></summary>

1. Verify config JSON is valid: `python3 -c "import json; json.load(open('...')); print('OK')"`
2. Use absolute path for `python3` in the config (not just `python3`)
3. Cmd+Q and reopen Claude Desktop
</details>

<details>
<summary><b>"SyntaxError: Invalid regular expression flags"</b></summary>

Gemini CLI needs Node.js 20+. The server already prepends `/opt/homebrew/bin` to PATH on macOS. If you still get this, check `node --version` and ensure you have Node 20+ installed.
</details>

<details>
<summary><b>Auth expired</b></summary>

Run `gemini`, sign in again, Ctrl+C to exit. Headless mode should work again.
</details>

<details>
<summary><b>"No module named 'mcp'"</b></summary>

Install mcp for the exact Python in your config:
```bash
/full/path/to/python3 -m pip install mcp
```
</details>

<details>
<summary><b>Timeouts on large tasks</b></summary>

Edit `server.py`, change `TIMEOUT_SECONDS = 300` to a higher value (e.g. `600`).
</details>

---

## How It Works

The MCP server (`server.py`) is a standard [FastMCP](https://gofastmcp.com) tool server that:

1. Receives JSON-RPC `tools/call` requests from Claude via stdio
2. Wraps every prompt with an orchestration preamble (instructs Gemini to return terse, structured data — no "Here is..." filler)
3. Spawns `gemini` as a subprocess with `-p` (headless), `-m` (model), `--output-format json`
4. Prepends `/opt/homebrew/bin` to subprocess PATH (fixes Node version issues on macOS GUI apps)
5. Parses Gemini's JSON response, extracts the answer and token stats
6. Returns the result to Claude via stdout

No external services. No API keys. No cloud dependencies beyond your existing Google account.

---

## Files

```
server.py          ← The MCP bridge (~200 lines of Python)
README.md          ← This file
LICENSE            ← MIT
```

After setup, these files live on your machine:

```
~/gemini-mcp/server.py                              ← The bridge
~/Library/Application Support/Claude/                ← Claude's config
  └── claude_desktop_config.json                     ← Points to server.py
~/.gemini/                                           ← Gemini CLI data
  ├── google_accounts.json                           ← Your Google auth
  └── settings.json                                  ← Gemini settings
```

---

## Uninstall

```bash
rm -rf ~/gemini-mcp
brew uninstall gemini-cli  # or: npm uninstall -g @google/gemini-cli
# Edit claude_desktop_config.json, remove the "gemini" entry
# Cmd+Q and reopen Claude Desktop
```

---

## License

MIT — use it however you want.

## Author

Built by [Ankit Dwivedi](https://ankitdwivedi.com) using Claude Code + Gemini CLI.
