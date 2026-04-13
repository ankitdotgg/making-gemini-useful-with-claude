# Security Policy

## Supported Versions

| Version | Supported |
|---|---|
| Latest on `main` | Yes |
| Older commits | No |

## Reporting a Vulnerability

**Do NOT open a public issue for security vulnerabilities.**

Email the maintainer or use GitHub's private vulnerability reporting:
1. Go to the repo's **Security** tab
2. Click **Report a vulnerability**
3. Describe the issue with steps to reproduce

Response time: within 48 hours.

## What Counts as a Security Issue

- Command injection via prompt or file paths
- OAuth token exposure in logs or responses
- Path traversal beyond `working_directory`
- Secrets leaking in error messages

## What Doesn't

- Rate limiting (that's Google's responsibility)
- Gemini CLI bugs (report to [google-gemini/gemini-cli](https://github.com/google-gemini/gemini-cli))
- Claude Desktop MCP behavior (report to [Anthropic](https://github.com/anthropics/claude-code))
