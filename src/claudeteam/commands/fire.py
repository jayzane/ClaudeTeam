"""`claudeteam fire <agent>`

Kill an agent's tmux window and mark its status.  Refuses to fire 'manager'
(too disruptive — kill the whole session if you want that).
"""
from __future__ import annotations

from claudeteam.agents import adapter_for_agent
from claudeteam.runtime import config, tmux
from claudeteam.store import local_facts
from claudeteam.util import error_exit, usage_error


USAGE = "usage: claudeteam fire <agent>"


def main(argv: list[str]) -> int:
    if len(argv) < 1:
        return usage_error(USAGE)
    agent = argv[0]

    if agent == "manager":
        return error_exit(
            "❌ refusing to fire manager (kill the tmux session yourself if you mean it)")

    session = config.session_name()
    target = tmux.Target(session, agent)
    if not tmux.has_window(target):
        print(f"⚠️  {agent} has no pane in session {session}")
        local_facts.upsert_status(agent, "已停止", "fired (no pane)")
        return 0
    # send interrupt key to cancel whatever's running, then kill the window
    tmux.send_keys(target, adapter_for_agent(agent).interrupt_key())
    tmux.kill_window(target)

    local_facts.upsert_status(agent, "已停止", "fired")
    print(f"✅ fired: {agent}")
    return 0
