import os
import re
import shlex
import subprocess


def run_tmux(*args: str) -> str:
    result = subprocess.run(
        ["tmux", *args],
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


TITLE_PREFIX = "cc:"
# Claude Code sets terminal titles starting with these status indicators
CLAUDE_TITLE_PREFIXES = ("✳", "⏺", "✻", "◆")


def _is_claude_pane(command: str, title: str) -> bool:
    if title.startswith(TITLE_PREFIX):
        return True
    # Claude binary reports its version as the process name
    if re.match(r"^\d+\.\d+", command):
        return True
    if title.startswith(CLAUDE_TITLE_PREFIXES):
        return True
    return False


def list_claude_panes() -> list[dict]:
    output = run_tmux("list-panes", "-a", "-F", "#{pane_id} #{pane_current_command} #{pane_title}")
    panes = []
    for line in output.splitlines():
        parts = line.split(" ", 2)
        if len(parts) < 3:
            continue
        pane_id = parts[0]
        command = parts[1]
        title = parts[2]
        if _is_claude_pane(command, title):
            display_title = title[len(TITLE_PREFIX):] if title.startswith(TITLE_PREFIX) else title
            panes.append({"pane_id": pane_id, "command": command, "title": display_title})
    return panes


def generate_name(task: str) -> str:
    words = task.split()[:5]
    name = "_".join(words)
    name = re.sub(r"[^a-zA-Z0-9_\-]", "", name)
    return (TITLE_PREFIX + name)[:40] or f"{TITLE_PREFIX}task"


def rename_pane(pane_id: str, name: str) -> None:
    run_tmux("select-pane", "-t", pane_id, "-T", name)


def create_pane(task: str, cwd: str | None = None) -> dict:
    work_dir = os.path.expanduser(cwd) if cwd else os.path.expanduser("~")
    pane_id = run_tmux("split-window", "-h", "-c", work_dir, "-P", "-F", "#{pane_id}")
    if not pane_id:
        raise RuntimeError("Failed to create tmux pane")
    cmd = f"claude --dangerously-skip-permissions {shlex.quote(task)}"
    send_to_pane(pane_id, cmd)
    name = generate_name(task)
    rename_pane(pane_id, name)
    return {"pane_id": pane_id, "title": name, "cwd": work_dir}


def send_to_pane(pane_id: str, text: str) -> None:
    run_tmux("send-keys", "-t", pane_id, text, "Enter")


def capture_pane(pane_id: str, lines: int = 50) -> str:
    output = run_tmux("capture-pane", "-pt", pane_id)
    tail = output.splitlines()[-lines:]
    return "\n".join(tail)


def kill_pane(pane_id: str) -> None:
    run_tmux("kill-pane", "-t", pane_id)


def resolve_pane(identifier: str) -> dict | None:
    panes = list_claude_panes()
    if identifier.startswith("%"):
        for pane in panes:
            if pane["pane_id"] == identifier:
                return pane
        return None
    identifier_lower = identifier.lower()
    for pane in panes:
        if identifier_lower in pane["title"].lower():
            return pane
    return None
