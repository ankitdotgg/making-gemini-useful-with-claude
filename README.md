<!-- Making Gemini Useful with Claude — by Ankit Dwivedi (github.com/ankitdotgg) -->
<!-- Source: https://github.com/ankitdotgg/making-gemini-useful-with-claude -->

# Making Gemini Useful with Claude

<p align="center">
  <img src="assets/banner.svg" alt="Making Gemini Useful with Claude — MCP Bridge" width="100%"/>
</p>

Use Google's Gemini (1M token context, free) directly from the Claude desktop app or Claude Code CLI. Claude orchestrates, Gemini does the heavy lifting. You save Claude usage.

**Setup time:** ~15 minutes. **Recurring cost:** $0.

## How It Works

```mermaid
flowchart TD
    U["👤 You"]
    C["🟠 Claude (orchestrator)"]
    M["🔌 MCP Bridge (Python)"]
    G["💎 Gemini CLI"]
    A["☁️ Google AI (free)"]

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

## Why It Matters

```mermaid
flowchart TD
    subgraph WITHOUT [WITHOUT]
        direction TD
        A["Upload 500k tokens to Claude"]
        B["Claude processes everything"]
        C["Result"]
        N1>500,000+ Claude tokens burned]

        A --> B
        B --> C
        C -.-> N1
    end

    subgraph WITH_BRIDGE [WITH BRIDGE]
        direction TD
        D["Send 50-token instruction"]
        E["Gemini reads 500k FREE"]
        F["Returns 200-token summary"]
        G["Claude displays"]
        N2>~250 Claude tokens · 2000x savings]

        D --> E
        E --> F
        F --> G
        G -.-> N2
    end

    style WITHOUT fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#c62828
    style WITH_BRIDGE fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#2e7d32

    classDef redNode fill:#ffcdd2,stroke:#b71c1c,color:#000000
    classDef greenNode fill:#c8e6c9,stroke:#1b5e20,color:#000000
    classDef redNote fill:#b71c1c,color:#ffffff,stroke:none
    classDef greenNote fill:#1b5e20,color:#ffffff,stroke:none

    class A,B,C redNode
    class D,E,F,G greenNode
    class N1 redNote
    class N2 greenNote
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

```
# What Claude actually sends (~50 tokens):
gemini_prompt(
  prompt="List the 5 most complex files as a table.",
  working_directory="/path/to/my/project",
  model="pro"
)

# Gemini reads the whole project in its own 1M context (free)
# Returns a 5-row table (~200 tokens)
# Total Claude spend: ~250 tokens instead of ~500,000
```

### Multi-model workflows

> "Use Gemini to research Next.js vs Remix, then give me your own opinion."

Gemini does the heavy research (free). Claude synthesizes and adds judgment (cheap).

---

## Models

| Alias | Speed | Best for |
|---|---|---|
| `auto` | Varies | Let Gemini decide (default) |
| `pro` | Slower | Code review, complex analysis, architecture |
| `flash` | Fast | Summaries, research, explanations |
| `flash-lite` | Fastest | Quick facts, simple lookups |

Aliases auto-resolve to Google's current best models. No updates needed when Google ships new versions.

---

## Rate Limits

| Tier | Requests/day | Models | Cost |
|---|---|---|---|
| Free (personal Google account) | 1,000 | Flash only | $0 |
| Google AI Pro | 1,500 | Pro + Flash | $20/mo |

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

## How It Works (Technical)

The MCP server (`server.py`) is a standard [FastMCP](https://gofastmcp.com) tool server that:

1. Receives JSON-RPC `tools/call` requests from Claude via stdio
2. Wraps every prompt with an orchestration preamble (terse, structured responses)
3. Spawns `gemini` as a subprocess with `-p` (headless), `-m` (model), `--output-format json`
4. Prepends `/opt/homebrew/bin` to subprocess PATH (fixes Node version issues on macOS GUI apps)
5. Parses Gemini's JSON response, extracts the answer and token stats
6. Returns the result to Claude via stdout

No external services. No API keys. No cloud dependencies beyond your existing Google account.

---

## Claude Code Slash Commands (Optional)

This repo includes 5 ready-to-use commands. Copy the `commands/` folder to your Claude config:

```bash
cp commands/*.md ~/.claude/commands/
```

| Command | What it does |
|---|---|
| `/gemini <task>` | General delegation — Gemini handles whatever you ask |
| `/gemini-review <path>` | Deep code review (security, performance, quality) via Gemini Pro |
| `/gemini-research <topic>` | Gemini researches, then Claude adds its own take |
| `/gemini-summarize <path>` | Summarize a file or entire folder |
| `/gemini-explain <path>` | Explain a codebase to a newcomer (onboarding) |

See [`examples/usage.md`](examples/usage.md) for real-world usage patterns.

---

## Repo Structure

```
making-gemini-useful-with-claude/
├── server.py              ← The MCP bridge (~200 lines)
├── commands/              ← Claude Code slash commands (copy to ~/.claude/commands/)
│   ├── gemini.md          ← /gemini — general delegation
│   ├── gemini-review.md   ← /gemini-review — deep code review
│   ├── gemini-research.md ← /gemini-research — research + synthesis
│   ├── gemini-summarize.md← /gemini-summarize — file/folder summary
│   └── gemini-explain.md  ← /gemini-explain — codebase onboarding
├── examples/
│   ├── claude-desktop-config.json  ← Sample config
│   └── usage.md                    ← Real-world usage patterns
├── assets/
│   └── banner.svg         ← Repo banner
├── LICENSE                ← MIT
└── README.md              ← This file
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

If you found this useful, a star helps others find it too.

<!-- github.com/ankitdotgg — ankitdwivedi.com -->
