# Contributing

Thanks for considering a contribution.

## How to Contribute

1. **Bug reports** — Open an issue with steps to reproduce.
2. **Feature requests** — Open an issue describing the use case.
3. **Code changes** — Fork → branch → PR against `main`.

## Pull Request Guidelines

- One logical change per PR.
- Test your changes: `python3 -c "import ast; ast.parse(open('server.py').read()); print('OK')"`
- Include a description of what changed and why.
- Keep `server.py` under 300 lines. This is intentionally a small tool.

## What We Accept

- Bug fixes (especially cross-platform: Windows/WSL, Linux)
- New model aliases when Google ships new families
- Improved error messages
- Documentation improvements

## What We Don't Accept

- API key authentication (this uses OAuth by design)
- External service dependencies (no cloud, no databases)
- Breaking changes to the MCP tool interface (`gemini_prompt` params)

## Style

- Python: follow existing patterns in `server.py`.
- Markdown: keep it concise — if it's longer than needed, shorten it.

## Attribution

All contributions are MIT licensed. Author attribution is preserved in the module docstring, MCP handshake, and response footer — please don't remove these.
