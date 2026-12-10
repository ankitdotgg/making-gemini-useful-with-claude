# Antigravity over ACP (the current route)

The original bridge in this repo (`server.py`) ran `gemini -p` headless on your personal Google sign-in. That route is closed. Google now suspends accounts for headless or third-party use of a personal Gemini or Antigravity sign-in, and it allows one appeal.

The route that still works is the one Google ships: the Antigravity CLI (`agy`) has a built-in **Agent Client Protocol (ACP)** server. An ACP client (an editor or agent app) starts `agy acp` as a local process and talks to it over stdio. Google's own binary handles sign-in and every call to Google. Your client only sends prompts and shows results.

```mermaid
flowchart TD
    U["You"]
    C["ACP client (T3 Code, Zed, ...)"]
    A["agy acp (official Antigravity CLI)"]
    G["Google (your personal sign-in)"]

    U -- "prompt" --> C
    C -- "ACP JSON-RPC over stdio" --> A
    A -- "OAuth, handled by agy" --> G
    G -. "response" .-> A
    A -. "result" .-> C
    C -. "answer" .-> U
```

## What changes compared to the old bridge

| | Old bridge (`server.py`) | ACP route |
|---|---|---|
| Who calls Google | A Python wrapper around `gemini -p` | `agy acp`, Google's own binary |
| Mode | Headless print mode | Interactive agent session inside a client |
| Sign-in | Shared with whatever runs the script | Personal OAuth, used by `agy` only |
| Claude in the loop | Claude calls Gemini as an MCP tool | You run Antigravity in its own session next to Claude |
| Status | Suspension risk | Supported |

The main trade-off: Claude can no longer call Gemini as a tool in the middle of its own turn. You run Antigravity as a separate agent in the same app, hand it the heavy reading, and paste or point Claude at the result.

## Setup (about 10 minutes)

1. Install the Antigravity CLI with Google's installer, from [antigravity.google/docs/getting-started](https://antigravity.google/docs/getting-started):

   ```bash
   # macOS and Linux
   curl -fsSL https://antigravity.google/cli/install.sh | bash

   # Windows PowerShell
   irm https://antigravity.google/cli/install.ps1 | iex
   ```

   The binary lands in `~/.local/bin/agy` on macOS and Linux, and in `C:\Users\<username>\AppData\Local\agy\bin` on Windows. Check it works:

   ```bash
   agy --version
   agy acp --help
   ```

2. Sign in once with your personal Google account:

   ```bash
   agy acp --login
   ```

   This opens a browser, completes the sign-in and exits.

3. Add Antigravity to an ACP client. Pick one of the options below.

### Option A: T3 Code

T3 Code has an Antigravity provider that runs `agy acp` for you.

1. Open Settings, then Providers.
2. Enable **Antigravity**.
3. Set the auth method to **Personal Google account** (`oauth-personal`). Leave the GCP project and location empty.
4. Leave the binary path empty if `agy` is on your `PATH`; otherwise paste the output of `which agy`.
5. Start a new thread with the Antigravity provider and pick a Gemini model.

From a Claude thread in T3 you can also hand work to Antigravity with T3's delegation, so Claude orchestrates and Antigravity does the reading in its own session.

### Option B: Zed

Add this to Zed's `settings.json`:

```json
{
  "agent_servers": {
    "Antigravity": {
      "type": "custom",
      "command": "agy",
      "args": ["acp"]
    }
  }
}
```

Open the Agent panel and start a new thread with **Antigravity**. Zed can also write this entry for you: Agent Settings, External Agents, Add Agent, Add Custom Agent. See [Zed's external agents docs](https://zed.dev/docs/ai/external-agents).

### Option C: any other ACP client

Every ACP client needs the same two things:

- command: `agy` (use the full path from `which agy` if the client does not inherit your shell `PATH`)
- args: `["acp"]`

Useful flags:

| Flag | Use |
|---|---|
| `--add-dir <path>` | Give the agent access to a folder (repeatable) |
| `--sandbox` | Restrict terminal commands |
| `--disable-telemetry` | Turn telemetry off |
| `--log-file <path>` | Write ACP logs somewhere you can read them |

Avoid `--dangerously-skip-permissions` unless you trust every prompt the client will send.

## Usage pattern that keeps the token savings

The old idea still holds: let Gemini read the big thing, let Claude work on the small result.

1. In an Antigravity session, ask it to read the large input and write a short extract to a file, for example: "Read ~/my-project and write the 5 most complex files, with one paragraph each, to /tmp/extract.md."
2. In your Claude session, point Claude at `/tmp/extract.md` and ask for the review or decision.

Claude reads a few thousand tokens instead of the whole project.

## Rules to stay safe

1. Use only `agy acp` with your personal sign-in. Do not run `agy -p` or `gemini -p` from scripts, cron jobs or other agents.
2. Do not put your Antigravity or Gemini sign-in into a proxy, a shared server, or any tool that lets other apps or people use it.
3. One person, one account, one machine you control.
4. If your account gets suspended, stop all automation on it before you appeal. Google allows one appeal.

## Troubleshooting

**`agy: command not found`** Run `which agy`. If empty, reinstall the CLI or add its folder to `PATH`. GUI apps on macOS may not read your shell `PATH`; use the full path in the client config.

**Client says authentication required** Run `agy acp --login` again in a terminal.

**Nothing happens and no error** Add `--log-file /tmp/agy-acp.log` to the args and read that file.
