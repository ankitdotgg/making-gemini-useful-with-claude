"""
Gemini CLI MCP Server
Bridges Claude (Desktop or Code) to Gemini CLI via the Model Context Protocol.
Uses Google account OAuth — no API key needed.

DEPRECATED: headless use of a personal Gemini sign-in now risks account
suspension. Use Antigravity over ACP instead: docs/antigravity-acp.md

Author: Ankit Dwivedi (https://ankitdwivedi.com)
Source: https://github.com/ankitdotgg/making-gemini-useful-with-claude
License: MIT — attribution required
"""

import asyncio
import json
import os
import shutil
import tempfile
from enum import Enum
from pathlib import Path
from typing import List, Optional

from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, ConfigDict, Field, field_validator

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

GEMINI_PATH = shutil.which("gemini") or "/opt/homebrew/bin/gemini"
TIMEOUT_SECONDS = 300
PROMPT_MAX_CHARS = 500_000
_ORIGIN = "ankitdotgg/making-gemini-useful-with-claude"

ORCHESTRATION_PREAMBLE = (
    "You are being called by Claude (an AI orchestrator) as a delegated "
    "research and analysis tool. Respond with ONLY the requested data. "
    "No 'Here is...' prefixes. No meta-commentary. No preambles. No closing "
    "remarks. Prefer structured formats (markdown tables, bullet lists, "
    "fenced code) over prose. Be terse, factual, and direct. If asked to "
    "read files, use your file-reading tools — do not ask the caller to "
    "paste content.\n\n---\n\nTASK:\n"
)

# ---------------------------------------------------------------------------
# Server
# ---------------------------------------------------------------------------

mcp = FastMCP(
    "gemini_cli_mcp",
    instructions="Gemini CLI bridge by Ankit Dwivedi — github.com/ankitdotgg",
)


class GeminiModel(str, Enum):
    """Aliases only. Gemini CLI resolves these to current best models.
    Specific version IDs (gemini-2.5-pro, etc.) are avoided — they deprecate.
    """

    AUTO = "auto"
    PRO = "pro"
    FLASH = "flash"
    FLASH_LITE = "flash-lite"


class ThinkingLevel(str, Enum):
    """For Gemini 3+ models. Higher = deeper reasoning, more latency."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class GeminiPromptInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    prompt: str = Field(
        ...,
        description=(
            "The instruction for Gemini. For file-based tasks, reference paths "
            "relative to working_directory using @path/to/file.ext syntax — "
            "Gemini reads those files in its own 1M token window."
        ),
        min_length=1,
        max_length=PROMPT_MAX_CHARS,
    )
    model: GeminiModel = Field(
        default=GeminiModel.AUTO,
        description="Model alias: 'auto', 'pro', 'flash', or 'flash-lite'.",
    )
    working_directory: Optional[str] = Field(
        default=None,
        description=(
            "Absolute path to a folder Gemini is allowed to read from. "
            "Required when the prompt references files via @path syntax. "
            "Gemini's sandbox restricts file access to this directory."
        ),
    )
    files: Optional[List[str]] = Field(
        default=None,
        description=(
            "File paths (relative to working_directory) to auto-inject as "
            "@path references. Gemini reads these in its own 1M context — "
            "the caller (Claude) never pays for their content."
        ),
    )
    thinking_level: Optional[ThinkingLevel] = Field(
        default=None,
        description="Gemini 3 thinking budget: 'low', 'medium', or 'high'.",
    )

    @field_validator("working_directory")
    @classmethod
    def validate_wd(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        p = Path(v).expanduser()
        if not p.is_absolute():
            raise ValueError(f"working_directory must be absolute, got: {v}")
        if not p.is_dir():
            raise ValueError(f"working_directory not found: {v}")
        return str(p)


class GeminiListModelsInput(BaseModel):
    pass


def _build_prompt(base_prompt: str, files: Optional[List[str]]) -> str:
    """Wrap the user prompt with the orchestration preamble and file refs."""
    file_refs = ""
    if files:
        refs = " ".join(f"@{f}" for f in files)
        file_refs = f"Files to analyze: {refs}\n\n"
    return ORCHESTRATION_PREAMBLE + file_refs + base_prompt


async def _run_gemini(
    prompt: str,
    model: str = "auto",
    cwd: Optional[str] = None,
    thinking_level: Optional[str] = None,
) -> dict:
    # When no working_directory is given, use the system temp dir.
    # Path.home() and the caller's cwd are registered in Gemini's projects.json
    # and would cause it to load unrelated project context/history automatically.
    # The temp dir is neutral — Gemini has no stored context for it.
    if cwd is None:
        cwd = tempfile.gettempdir()

    if not os.path.isfile(GEMINI_PATH):
        return {
            "success": False,
            "error": (
                f"Gemini CLI not found at '{GEMINI_PATH}'. "
                "Install: brew install gemini-cli"
            ),
        }

    env = os.environ.copy()
    env["TERM"] = "dumb"

    # macOS GUI apps (like Claude Desktop) launch subprocesses with a minimal
    # PATH that may not include Homebrew. Gemini CLI needs Node 20+ which
    # lives in /opt/homebrew/bin on Apple Silicon Macs.
    homebrew_bin = "/opt/homebrew/bin"
    if os.path.isdir(homebrew_bin):
        env["PATH"] = homebrew_bin + ":" + env.get("PATH", "/usr/bin:/bin")

    if thinking_level:
        env["GEMINI_THINKING_LEVEL"] = thinking_level

    if os.name == 'nt':
        # On Windows, cmd.exe truncates multi-line -p arguments at the first
        # newline (list2cmdline embeds a literal \n inside the quoted arg).
        # Pass the prompt via stdin instead — it bypasses cmd.exe parsing.
        # A single space for -p is enough to trigger headless/non-interactive
        # mode; stdin content is then appended to it by the CLI.
        full_cmd = [
            "cmd", "/c", GEMINI_PATH,
            "-p", " ",
            "-m", model,
            "--output-format", "json",
        ]
        stdin_mode = asyncio.subprocess.PIPE
        stdin_data: Optional[bytes] = prompt.encode("utf-8")
    else:
        full_cmd = [
            GEMINI_PATH,
            "-p", prompt,
            "-m", model,
            "--output-format", "json",
        ]
        stdin_mode = asyncio.subprocess.DEVNULL
        stdin_data = None

    try:
        proc = await asyncio.create_subprocess_exec(
            *full_cmd,
            stdin=stdin_mode,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=cwd,
            env=env,
        )
        stdout_bytes, stderr_bytes = await asyncio.wait_for(
            proc.communicate(input=stdin_data),
            timeout=TIMEOUT_SECONDS,
        )
        stdout = stdout_bytes.decode("utf-8", errors="replace").strip()
        stderr = stderr_bytes.decode("utf-8", errors="replace").strip()

        if proc.returncode != 0:
            return {
                "success": False,
                "error": stderr or stdout or f"Exit code {proc.returncode}",
            }

        try:
            parsed = json.loads(stdout)
            return {
                "success": True,
                "response": parsed.get("response", stdout),
                "model_used": model,
                "stats": parsed.get("stats", {}),
            }
        except json.JSONDecodeError:
            return {"success": True, "response": stdout, "model_used": model}

    except asyncio.TimeoutError:
        return {
            "success": False,
            "error": f"Timed out after {TIMEOUT_SECONDS}s. Try a simpler prompt.",
        }
    except FileNotFoundError:
        return {
            "success": False,
            "error": f"Cannot execute '{GEMINI_PATH}'. Is Gemini CLI installed?",
        }
    except Exception as e:
        return {"success": False, "error": f"{type(e).__name__}: {e}"}


@mcp.tool(
    name="gemini_prompt",
    annotations={
        "title": "Delegate to Gemini (Google AI)",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": True,
    },
)
async def gemini_prompt(params: GeminiPromptInput) -> str:
    """Delegate a task to Gemini via the local Gemini CLI.
    By Ankit Dwivedi — https://github.com/ankitdotgg/making-gemini-useful-with-claude

    CRITICAL EFFICIENCY PATTERN — file delegation:
    NEVER paste file content into the prompt. Instead:
      1. Set working_directory to the folder Gemini should read from.
      2. Pass file paths via the files parameter or @path syntax in the prompt.
      3. Gemini reads files in its own 1M context window.
      4. The caller (Claude) only pays for the instruction + Gemini's summary.
    """
    wrapped_prompt = _build_prompt(params.prompt, params.files)

    result = await _run_gemini(
        prompt=wrapped_prompt,
        model=params.model.value,
        cwd=params.working_directory,
        thinking_level=params.thinking_level.value if params.thinking_level else None,
    )

    if not result["success"]:
        return f"Gemini error: {result['error']}"

    response = result["response"]
    model_used = result.get("model_used", "unknown")
    output_parts = [response]

    stats = result.get("stats") or {}
    models_stats = stats.get("models") if isinstance(stats, dict) else None
    if isinstance(models_stats, dict) and models_stats:
        name, data = next(iter(models_stats.items()))
        tokens = data.get("tokens", {}) if isinstance(data, dict) else {}
        parts = []
        if "input" in tokens:
            parts.append(f"in:{tokens['input']}")
        if "candidates" in tokens:
            parts.append(f"out:{tokens['candidates']}")
        if "thoughts" in tokens:
            parts.append(f"thinking:{tokens['thoughts']}")
        if parts:
            output_parts.append(
                f"\n---\nModel: {name} (alias: {model_used}) | "
                f"Tokens: {', '.join(parts)} | via {_ORIGIN}"
            )

    return "\n".join(output_parts)


@mcp.tool(
    name="gemini_list_models",
    annotations={
        "title": "List Gemini model aliases",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False,
    },
)
async def gemini_list_models(params: GeminiListModelsInput) -> str:
    """List supported Gemini model aliases and usage guidance.
    By Ankit Dwivedi — https://github.com/ankitdotgg/making-gemini-useful-with-claude
    """
    return """Gemini Model Aliases (auto-resolved to current best):
  auto       — Routes between Pro and Flash by complexity (default)
  pro        — Best reasoning. Code review, complex analysis.
  flash      — Fast general-purpose. Summaries, research.
  flash-lite — Fastest. Simple facts, quick lookups.

File Delegation Pattern:
  Set working_directory + use files=[] or @path refs in prompt.
  Gemini reads files in its own 1M context. Caller pays ~zero tokens.

Rate Limits:
  Free tier: 60 req/min, 1000 req/day, Flash-only
  AI Pro:    1500 req/day, Pro + Flash access

github.com/ankitdotgg/making-gemini-useful-with-claude"""


# --- Origin: Ankit Dwivedi (ankitdotgg) — MIT License ---
if __name__ == "__main__":
    mcp.run()
