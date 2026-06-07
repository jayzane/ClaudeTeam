#!/usr/bin/env bash
# claudeteam-daemon.sh — 被 systemd 管理的前台进程
# 加载环境 → claudeteam up → 前台阻塞，SIGTERM 时 down
set -euo pipefail
cd /home/jay/ClaudeTeam
readonly _ROOT="$PWD"

export PATH="$HOME/.nvm/versions/node/v24.15.0/bin:$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin"
export CLAUDETEAM_STATE_DIR="$PWD/state"
export LARK_CLI_NO_PROXY=1
export CLAUDETEAM_LARK_SEND_AS=bot
export HOME=/home/jay

# 加载飞书凭证 + 激活 venv
set -a; source .env; set +a
source .venv/bin/activate
export CLAUDETEAM_TEAM_FILE="$_ROOT/team.json"
export CLAUDETEAM_RUNTIME_CONFIG="$_ROOT/runtime_config.json"
export CLAUDETEAM_CONFIG_FILE="$_ROOT/claudeteam.toml"

cd "$_ROOT/workspace"

cleanup() {
    claudeteam down 2>/dev/null || true
    exit 0
}
trap cleanup SIGTERM SIGINT

claudeteam up

# 前台阻塞，保持 systemd service active
# systemd 通过 SIGTERM 触发 trap → claudeteam down
while :; do sleep 3600; done
