> Retired: this describes the old MCP bridge. Use the current route instead: [antigravity-acp.md](antigravity-acp.md).

# Slash Commands (Claude Code)

Copy all commands to your Claude Code config:

```bash
cp commands/*.md ~/.claude/commands/
```

## Available Commands

| Command | What it does |
|---|---|
| `/gemini <task>` | General delegation - Gemini handles whatever you ask |
| `/gemini-review <path>` | Deep code review (security, performance, quality) via Gemini Pro |
| `/gemini-research <topic>` | Gemini researches, then Claude adds its own take |
| `/gemini-summarize <path>` | Summarize a file or entire folder |
| `/gemini-explain <path>` | Explain a codebase to a newcomer (onboarding) |

## Examples

```bash
/gemini What's the best ORM for SQLite in Node.js?
/gemini-review ~/my-app/src
/gemini-research Tailscale vs WireGuard for a home lab
/gemini-summarize ~/Documents/meeting-notes
/gemini-explain ~/unfamiliar-repo
```

See [`examples/usage.md`](../examples/usage.md) for multi-step workflow patterns.
