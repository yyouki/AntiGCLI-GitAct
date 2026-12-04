#!/usr/bin/env python3
"""Run a multi-turn Antigravity headless session and render its event stream."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
from pathlib import Path

LOG_PATH = Path("antigravity-session.log")
MAX_PROMPTS = 10
MAX_PROMPT_LENGTH = 20_000


def emit(message: str, *, end: str = "\n") -> None:
    """Write terminal output to both Actions logs and the downloadable log."""
    with LOG_PATH.open("a", encoding="utf-8") as log_file:
        log_file.write(message + end)
    print(message, end=end, flush=True)


def read_stderr(stream, lock: threading.Lock) -> None:
    """Forward CLI diagnostics without blocking the event-stream reader."""
    for line in iter(stream.readline, ""):
        text = line.rstrip()
        if text:
            with lock:
                emit("[agy] " + text)
    stream.close()


def write_prompts(stream, prompts: list[str]) -> None:
    """Feed turns on a separate thread so stdout can be drained concurrently."""
    try:
        for prompt in prompts:
            event = {"event": "user", "message": {"content": prompt}}
            stream.write(json.dumps(event, ensure_ascii=False) + "\n")
            stream.flush()
    except BrokenPipeError:
        pass
    finally:
        stream.close()


def main() -> int:
    if not os.environ.get("GEMINI_API_KEY"):
        print("GEMINI_API_KEY is required.", file=sys.stderr)
        return 2

    prompts = [
        line.strip()
        for line in os.environ.get("AGY_PROMPTS", "").splitlines()
        if line.strip()
    ]
    if not prompts:
        print("Provide at least one non-empty prompt.", file=sys.stderr)
        return 2
    if len(prompts) > MAX_PROMPTS:
        print("Maximum number of turns is {}.".format(MAX_PROMPTS), file=sys.stderr)
        return 2
    if any(len(prompt) > MAX_PROMPT_LENGTH for prompt in prompts):
        print("Each prompt must be at most {} characters.".format(MAX_PROMPT_LENGTH), file=sys.stderr)
        return 2

    LOG_PATH.write_text("", encoding="utf-8")
    emit("╭──────────────────────────────────────────────╮")
    emit("│              ANTIGRAVITY SESSION             │")
    emit("╰──────────────────────────────────────────────╯")
    emit("[system] Starting {} turn(s) in one session.".format(len(prompts)))
    emit("[system] Streaming agent events from the official agy CLI.")
    emit("")

    command = [
        "agy",
        "--input-format",
        "stream-json",
        "--output-format",
        "stream-json",
    ]

    try:
        process = subprocess.Popen(
            command,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            bufsize=1,
        )
    except FileNotFoundError:
        emit("[error] agy was not found. Check the installation step.")
        return 127

    assert process.stdin is not None
    assert process.stdout is not None
    assert process.stderr is not None

    stderr_lock = threading.Lock()
    stderr_thread = threading.Thread(
        target=read_stderr,
        args=(process.stderr, stderr_lock),
        daemon=True,
    )
    writer_thread = threading.Thread(
        target=write_prompts,
        args=(process.stdin, prompts),
        daemon=True,
    )
    stderr_thread.start()
    writer_thread.start()

    final_status = None
    conversation_id = None
    usage = None
    result_count = 0
    all_turns_succeeded = True

    for raw_line in process.stdout:
        raw_line = raw_line.strip()
        if not raw_line:
            continue

        try:
            event = json.loads(raw_line)
        except json.JSONDecodeError:
            emit("[warning] Unrecognized CLI output: " + raw_line)
            continue

        event_type = event.get("event")
        if event_type == "init":
            conversation_id = event.get("conversation_id")
            mode = event.get("init", {}).get("permission_mode", "unknown")
            emit("[session] Connected · permission mode: {}".format(mode))
            if conversation_id:
                emit("[session] Conversation: " + conversation_id)
        elif event_type == "step_update":
            step = event.get("step_update", {})
            step_type = step.get("step_type", "step")
            state = step.get("state", "")
            if step_type == "tool":
                tool_name = step.get("tool_name", "tool")
                emit("\n[tool] {} · {}".format(tool_name, state or "event"))
            elif step_type == "agent_response":
                delta = step.get("text_delta", "")
                if delta:
                    emit(delta, end="")
            elif step_type == "checkpoint":
                emit("\n[checkpoint] Agent checkpoint reached.")
        elif event_type == "result":
            result = event.get("result", {})
            result_count += 1
            final_status = result.get("status")
            all_turns_succeeded = all_turns_succeeded and final_status == "SUCCESS"
            usage = result.get("usage")
            duration = result.get("duration_seconds")
            emit("\n")
            emit("[result] Turn {} status: {}".format(result_count, final_status or "unknown"))
            if duration is not None:
                emit("[result] Session duration: {} seconds".format(duration))
            if usage:
                emit(
                    "[usage] input={} output={} total={}".format(
                        usage.get("input_tokens", 0),
                        usage.get("output_tokens", 0),
                        usage.get("total_tokens", 0),
                    )
                )
            response = result.get("response")
            if response:
                emit("[response]")
                emit(response.rstrip())
        else:
            emit("[event] {}".format(event_type or "unknown"))

    return_code = process.wait()
    writer_thread.join(timeout=2)
    stderr_thread.join(timeout=2)

    summary_lines = [
        "## AntiGCLI session",
        "",
        "- **CLI exit code:** {}".format(return_code),
        "- **Final agent status:** {}".format(final_status or "not reported"),
        "- **Turns completed:** {} / {}".format(result_count, len(prompts)),
    ]
    if conversation_id:
        summary_lines.append("- **Conversation ID:** {}".format(conversation_id))
    if usage:
        summary_lines.append(
            "- **Token usage:** {} total".format(usage.get("total_tokens", "unknown"))
        )

    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as summary_file:
            summary_file.write("\n".join(summary_lines) + "\n")

    if return_code != 0 or not all_turns_succeeded or result_count != len(prompts):
        emit("[system] Session finished with an error or incomplete turn sequence.")
        return return_code or 1

    emit("[system] Session completed successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
