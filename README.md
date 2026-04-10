# TeleClaude

Control multiple [Claude CLI](https://claude.ai/download) sessions running inside tmux — from your phone via Telegram.

> **What it does:** You send a message on Telegram, TeleClaude opens a new tmux pane in any folder you specify, launches `claude`, and sends your task as the opening prompt. You can check output, send `continue`, or kill sessions — all remotely.

---

## Requirements

| Requirement | Notes |
|---|---|
| macOS | Tested on macOS; tmux required |
| [tmux](https://github.com/tmux/tmux) | `brew install tmux` |
| [Claude CLI](https://claude.ai/download) | Must be available as `claude` on your PATH |
| [uv](https://github.com/astral-sh/uv) | Python package manager — `brew install uv` |
| Telegram bot token | Free — create one with @BotFather (see below) |
| Your Telegram user ID | Get it from [@userinfobot](https://t.me/userinfobot) |

---

## Step 1 — Create a Telegram Bot

1. Open Telegram and message **[@BotFather](https://t.me/BotFather)**.
2. Send `/newbot` and follow the prompts:
   - **Name**: anything you like (e.g. `TeleClaude`)
   - **Username**: must end in `bot` (e.g. `teleclaude_bot`)
3. BotFather gives you a **bot token** that looks like:
   ```
   123456789:AAFxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   ```
4. Message **[@userinfobot](https://t.me/userinfobot)** to get your **numeric Telegram user ID**.

> Keep your bot token secret — anyone with it can control your bot.

---

## Step 2 — Install & Configure

```bash
# Clone the repo
git clone https://github.com/your-username/TeleClaude.git
cd TeleClaude

# Copy the example config and fill in your values
cp .env.example .env
```

Open `.env` and set:

```env
TELEGRAM_BOT_TOKEN=123456789:AAFxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
AUTHORIZED_USERS=123456789
```

For multiple authorized users, separate IDs with commas: `AUTHORIZED_USERS=111,222,333`

```bash
# Install dependencies
uv sync
```

---

## Step 3 — Run the Bot

The bot **must run inside a tmux session** so it can create and manage panes.

```bash
# Start a new tmux session
tmux new-session -s teleclaude

# Run the bot (inside that session)
make run
```

Detach from the session with `Ctrl+B D` — the bot keeps running in the background.

---

## Usage

### Opening Claude in a project

```
/new fix the login bug
```
Opens Claude in your home directory (`~`) with that task.

```
/new ~/code/myapp refactor the auth module
```
Opens Claude in `~/code/myapp` with that task.

```
/new /Users/david/work/api add rate limiting
```
Absolute paths work too.

### All Commands

| Command | What it does |
|---|---|
| `/start` | Show available commands |
| `/new <task>` | Open Claude in `~` with the given task |
| `/new /path/to/project <task>` | Open Claude in a specific folder with the given task |
| `/status` | List all active Claude panes (id, title, directory) |
| `/list` | Short list of active panes |
| `/capture <id\|name>` | Show the last ~50 lines of output from a pane |
| `/continue` | Send `continue` to all active Claude panes |
| `/continue <id\|name>` | Send `continue` to a specific pane |
| `/kill <id\|name>` | Kill a pane |

### Identifying panes

- **By ID**: use the tmux pane ID, e.g. `%3` → `/capture %3`
- **By name**: case-insensitive substring match on the pane title → `/capture refactor`

---

## How It Works

TeleClaude sits in its own tmux pane and uses subprocess calls to drive tmux:

```
Your phone (Telegram)
       │
       ▼
  TeleClaude bot  ──── tmux split-window -c ~/code/myproject
  (runs in tmux)  ──── tmux send-keys "fix the auth bug" Enter
                  ──── tmux capture-pane -pt %3
```

It does not need to live inside your project folders — it just talks to tmux.

---

## License

MIT License — see [LICENSE](LICENSE).
