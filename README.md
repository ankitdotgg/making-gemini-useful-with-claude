<!-- Making Gemini Useful with Claude — by Ankit Dwivedi (github.com/ankitdotgg) -->
<!-- Source: https://github.com/ankitdotgg/making-gemini-useful-with-claude -->

# Making Gemini Useful with Claude

<p align="center">
  <img src="assets/banner.svg" alt="Making Gemini Useful with Claude — MCP Bridge" width="100%"/>
</p>

Use Gemini's 1M token context (free) inside Claude Desktop and Claude Code. Claude orchestrates, Gemini does the heavy lifting.

**15 min setup · $0 recurring · ~200 lines of Python**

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

```bash
# 1. Install
brew install gemini-cli          # or: npm install -g @google/gemini-cli

# 2. Authenticate (one-time)
gemini                           # browser opens → sign in → Ctrl+C

# 3. Install MCP dependency
python3 -m pip install mcp

# 4. Download the bridge
mkdir -p ~/gemini-mcp
curl -o ~/gemini-mcp/server.py \
  https://raw.githubusercontent.com/ankitdotgg/making-gemini-useful-with-claude/main/server.py
```

**5. Add to Claude Desktop config** (`~/Library/Application Support/Claude/claude_desktop_config.json`):

```json
"gemini": {
  "command": "python3",
  "args": ["/Users/YOUR_USERNAME/gemini-mcp/server.py"],
  "env": {}
}
```

> Use `which python3` for the full path. Replace `YOUR_USERNAME` with your username.

**6. Restart Claude Desktop** (Cmd+Q → reopen) and test:

> "Use Gemini Flash to tell me a fun fact about the moon."

---

## Usage

| You say | What happens |
|---|---|
| "Use Gemini to explain X" | Auto model picks Pro or Flash |
| "Ask Gemini Pro to review this code" | Deep reasoning |
| "Use Gemini Flash to summarize this" | Fast |
| "Use Gemini Flash-Lite for a quick answer" | Fastest |

### File delegation (the real power)

> "Use Gemini Pro to read ~/my-project and list the 5 most complex files."

Claude sends ~50 tokens. Gemini reads the whole project in its 1M context (free). You get a compact table back. **Claude spent ~250 tokens instead of 500,000.**

---

## Models

| Alias | Best for |
|---|---|
| `auto` | Let Gemini decide (default) |
| `pro` | Code review, complex analysis |
| `flash` | Summaries, research |
| `flash-lite` | Quick facts, bulk tasks |

Aliases auto-resolve to Google's latest. No updates needed when new models ship.

## Rate Limits

| Tier | Requests/day | Models | Cost |
|---|---|---|---|
| Free | 1,000 | Flash only | $0 |
| AI Pro | 1,500 | Pro + Flash | $20/mo |

---

## Slash Commands (Claude Code)

Copy to `~/.claude/commands/`:

```bash
cp commands/*.md ~/.claude/commands/
```

| Command | What it does |
|---|---|
| `/gemini <task>` | General delegation |
| `/gemini-review <path>` | Deep code review via Pro |
| `/gemini-research <topic>` | Research + Claude synthesis |
| `/gemini-summarize <path>` | Summarize file or folder |
| `/gemini-explain <path>` | Explain codebase to a newcomer |

---

## FAQ

**Q: Gemini's summary misses context that Opus would catch?**
Don't ask Gemini to judge. Ask it to extract. Gemini reads 500k → returns 3k of relevant code → Opus reviews those 3k with full depth. Opus on 3k focused tokens beats Opus on 200k unfocused tokens.

**Q: Can I use Haiku agents?**
Yes. Haiku spawns → calls `gemini_prompt` → Gemini does the 1M-token read → Haiku receives a 200-token summary. Cheapest possible Claude-side spend.

**Q: Does this fix Gemini CLI's slow startup?**
No. Cold start is ~4-8s (Node boot + OAuth). Doesn't matter — you're using this for 15-30 second tasks where 4s is noise.

**Q: Can this create images?**
Not yet. Headless mode only returns text. Image models exist but aren't exposed through `-p`. Architecture supports it when Google adds it.

**Q: Is this a Google ToS violation?**
No. Claude never touches your OAuth. The script calls Google's own CLI as a subprocess on your machine with your credentials. The `-p` flag and `--output-format json` exist for programmatic use. Google ships this via Homebrew. Zero bans reported across 22,000+ GitHub issues.

**Q: Why not just use shorter prompts to save tokens?**
Do both. Short prompts cut output ~3x. The bridge cuts input ~2000x. They stack. **650x combined reduction.**

---

## Troubleshooting

<details>
<summary><b>"Gemini CLI not found"</b></summary>
Run <code>which gemini</code>. Update <code>GEMINI_PATH</code> in server.py.
</details>

<details>
<summary><b>Claude doesn't show the tool</b></summary>
Use absolute python3 path in config. Verify JSON is valid. Cmd+Q and reopen.
</details>

<details>
<summary><b>"SyntaxError: Invalid regular expression flags"</b></summary>
Gemini needs Node 20+. server.py already prepends /opt/homebrew/bin to PATH. Check <code>node --version</code>.
</details>

<details>
<summary><b>Auth expired</b></summary>
Run <code>gemini</code>, sign in again, Ctrl+C.
</details>

<details>
<summary><b>Timeouts</b></summary>
Edit server.py, increase <code>TIMEOUT_SECONDS</code>.
</details>

---

## Repo Structure

```
├── server.py              ← MCP bridge (~200 lines)
├── commands/              ← Claude Code slash commands
├── examples/              ← Config samples + usage patterns
├── assets/                ← Banner
├── LICENSE                ← MIT
└── README.md
```

---

## License

MIT — use it however you want.

## Author

Built by [Ankit Dwivedi](https://ankitdwivedi.com) using Claude Code + Gemini CLI.

If you found this useful, a star helps others find it too.

<!-- github.com/ankitdotgg — ankitdwivedi.com -->
