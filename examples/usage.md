<!-- github.com/ankitdotgg/making-gemini-useful-with-claude -->
> Retired: this describes the old MCP bridge. Use the current route instead: [../docs/antigravity-acp.md](../docs/antigravity-acp.md).

# Usage Examples

Examples showing how to use the Gemini bridge effectively.

---

## Basic Prompts (Claude Desktop or Claude Code)

### Quick fact
> "Use Gemini Flash-Lite to tell me what UASP support means for SSD enclosures."

### Summarize a document
> "Use Gemini Flash to summarize ~/Downloads/quarterly-report.pdf in 5 bullets."

### Code review
> "Use Gemini Pro to review all files in ~/my-app/src and list security issues as a table."

### Research + synthesis
> "Use Gemini to research the pros and cons of Postgres vs SQLite for a self-hosted app with 2-30 users. Then give me your own recommendation."

---

## File Delegation (the power move)

### Analyze an entire codebase
> "Use Gemini Pro to read my project at ~/Desktop/my-app and tell me where the highest complexity lives."

**What happens behind the scenes:**
- Claude sends ~50 tokens (the instruction + file path)
- Gemini reads the entire codebase in its 1M context window (free)
- Gemini returns a compact summary (~200 tokens)
- Claude displays it
- **Total Claude spend: ~250 tokens instead of ~500,000**

### Compare two folders
> "Use Gemini Pro to read both ~/project-v1/src and ~/project-v2/src and tell me what changed architecturally."

### Analyze config files
> "Use Gemini Flash to read all YAML files in ~/infra and check for misconfigurations."

---

## Slash Commands (Claude Code only)

```bash
# General delegation
/gemini What's the best way to handle auth in a self-hosted app?

# Code review
/gemini-review ~/my-project/src

# Research with Claude's synthesis
/gemini-research Tailscale vs WireGuard for a home lab

# Summarize files or folders
/gemini-summarize ~/Documents/meeting-notes

# Explain a codebase to a newcomer
/gemini-explain ~/open-source-contribution
```

---

## Multi-Step Workflows

### Research → Decide → Implement
```
1. "Use Gemini to research the top 5 Node.js ORMs for SQLite."
2. "Based on Gemini's findings, which one should I use for a 2-user finance app?"
3. "Now help me set it up."
```

### Review → Fix → Verify
```
1. "/gemini-review ~/my-app/server"
2. "Fix the top 3 issues Gemini found."
3. "/gemini-review ~/my-app/server"  (verify fixes)
```

### Onboard → Explore → Contribute
```
1. "/gemini-explain ~/unfamiliar-repo"
2. "Use Gemini to find where the auth middleware is implemented."
3. "Now help me add rate limiting to that middleware."
```
