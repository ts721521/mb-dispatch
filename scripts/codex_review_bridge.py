"""Run one reviewer work item through the installed Codex CLI."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

ERROR_PREFIX = "codex review bridge error: "


class BridgeError(RuntimeError):
    """A safe, user-actionable Codex review failure."""


def _fail(message: str) -> None:
    print(f"{ERROR_PREFIX}{message}", file=sys.stderr)
    raise SystemExit(2)


def _input() -> dict:
    raw = os.environ.get("MB_DISPATCH_INPUT_JSON")
    if not raw:
        raise BridgeError("MB_DISPATCH_INPUT_JSON is missing")
    try:
        value = json.loads(raw)
    except json.JSONDecodeError:
        raise BridgeError("MB_DISPATCH_INPUT_JSON is not valid JSON") from None
    if not isinstance(value, dict) or not isinstance(value.get("route"), dict):
        raise BridgeError("MB_DISPATCH_INPUT_JSON is missing route data")
    route = value["route"]
    if any(not isinstance(route.get(name), str) or not route[name].strip() for name in ("provider", "model")):
        raise BridgeError("MB_DISPATCH_INPUT_JSON is missing provider or model")
    return value


def codex_executable() -> Path:
    configured = os.environ.get("CODEX_CLI_PATH")
    if configured:
        candidate = Path(configured).expanduser()
        if candidate.is_file():
            return candidate
        raise BridgeError("CODEX_CLI_PATH does not point to a file")
    discovered = shutil.which("codex")
    if discovered:
        return Path(discovered)
    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        root = Path(local_app_data) / "OpenAI" / "Codex" / "bin"
        candidates = sorted(
            (path for path in root.glob("*/codex.exe") if path.is_file()),
            key=lambda path: path.stat().st_mtime,
            reverse=True,
        )
        if candidates:
            return candidates[0]
    raise BridgeError("Codex CLI is unavailable; install Codex or set CODEX_CLI_PATH")


def _prompt(payload: dict) -> str:
    task = payload.get("task")
    role_prompt = payload.get("role_prompt")
    if not isinstance(task, dict) or not isinstance(role_prompt, str) or not role_prompt.strip():
        raise BridgeError("MB_DISPATCH_INPUT_JSON is missing task or role prompt")
    contract = {
        "status": "complete|blocked|changes-requested|comment",
        "changed_files": [],
        "verification": [],
        "blockers": [],
    }
    return "\n\n".join((
        role_prompt.strip(),
        "Use the Codex CLI review session. Inspect only the requested diff and verification evidence. Do not edit files.",
        "Work item JSON:\n" + json.dumps(task, ensure_ascii=False, sort_keys=True),
        "End with one fenced json block containing exactly this result shape:\n"
        + json.dumps(contract, ensure_ascii=False),
    ))


def _result(text: str) -> dict:
    matches = re.findall(r"```json\s*(\{.*?\})\s*```", text, flags=re.DOTALL)
    if not matches:
        raise BridgeError("Codex review did not return the required JSON result")
    try:
        value = json.loads(matches[-1])
    except json.JSONDecodeError:
        raise BridgeError("Codex review returned invalid JSON") from None
    if not isinstance(value, dict):
        raise BridgeError("Codex review returned an invalid result")
    return value


def main() -> int:
    try:
        payload = _input()
        route = payload["route"]
        executable = codex_executable()
        completed = subprocess.run(
            [
                str(executable),
                "exec",
                "review",
                "--json",
                "--ephemeral",
                "-m", route["model"],
                "-c", f'model_provider={json.dumps(route["provider"])}',
                "-",
            ],
            input=_prompt(payload),
            text=True,
            capture_output=True,
            check=False,
            timeout=3600,
        )
        if completed.returncode != 0:
            raise BridgeError("Codex CLI review failed")
        reported = {
            "session_id": f"codex-review-{uuid.uuid4().hex}",
            "provider": route["provider"],
            "model": route["model"],
            "reasoning_effort": route.get("reasoning_effort", "high"),
            "service_tier": route.get("service_tier", "standard"),
            "result": _result(completed.stdout),
        }
    except subprocess.TimeoutExpired:
        _fail("Codex CLI review timed out")
    except BridgeError as exc:
        _fail(str(exc))
    print(json.dumps(reported, ensure_ascii=False, sort_keys=True, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
