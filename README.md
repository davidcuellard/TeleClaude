# TeleClaude

Control multiple Claude CLI sessions running inside tmux via a Telegram bot.

## How It Works

TeleClaude runs as a bot process inside a tmux session. When you send a command from Telegram, the bot uses `tmux` subprocess calls to:

1. **Detect** panes where the running command is `claude`
2. **Create** new panes in any folder you specify, launch `claude`, and send your task as a prompt
3. **Capture** output, send `continue`, or kill panes — all from your phone

```
Your phone (Telegram)
       │
       ▼
   TeleClaude bot  ──── tmux split-window -c ~/code/myproject
   (runs in tmux)  ──── tmux send-keys "fix the auth bug" Enter
                   ──── tmux capture-pane -pt %3
```

The bot and your project folders are completely independent. TeleClaude just lives in its own folder and talks to tmux — it does not need to be inside your project.

## Prerequisites

- macOS with [tmux](https://github.com/tmux/tmux) installed
- [Claude CLI](https://claude.ai/download) available as `claude` on PATH
- [uv](https://github.com/astral-sh/uv) installed
- A Telegram bot token (see below)
- Your Telegram user ID (use [@userinfobot](https://t.me/userinfobot))

## Creating a Telegram Bot with BotFather

1. Open Telegram and search for **@BotFather** or open [t.me/BotFather](https://t.me/BotFather).
2. Send `/start` to begin.
3. Send `/newbot` — BotFather will ask for:
   - **Name**: a display name (e.g. `TeleClaude`)
   - **Username**: must end in `bot` (e.g. `teleclaude_bot`)
4. BotFather replies with your **bot token** — a string like:
   ```
   123456789:AAFxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   ```
5. Copy that token into your `.env` file:
   ```
   TELEGRAM_BOT_TOKEN=123456789:AAFxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   ```
6. To get your **Telegram user ID**, message [@userinfobot](https://t.me/userinfobot) — it replies with your numeric ID. Add it to `.env`:
   ```
   AUTHORIZED_USERS=123456789
   ```
   For multiple users, separate with commas: `AUTHORIZED_USERS=111,222,333`

> **Security**: keep your bot token secret. Anyone with the token can control your bot.

## Setup

```bash
# 1. Enter the TeleClaude directory (wherever you cloned it)
cd ~/code/TeleClaude

# 2. Create .env from template
cp .env.example .env
# Edit .env — fill in TELEGRAM_BOT_TOKEN and AUTHORIZED_USERS

# 3. Install dependencies
uv sync

# 4. Start a tmux session and run the bot inside it
tmux new-session -s teleclaude
make run
```

The bot now runs in a dedicated tmux pane. You can detach from it (`Ctrl+B D`) and it keeps running in the background.

## Starting Claude in Your Projects

When you use `/new`, you tell the bot **which folder** to open Claude in. The bot lives in `~/code/TeleClaude` but Claude will open wherever you point it:

```
# Open Claude in your home directory (default)
/new fix the login bug

# Open Claude in a specific project
/new ~/code/myapp refactor the auth module

# Open Claude in any absolute path
/new /Users/david/work/api-service add rate limiting
```

The bot creates a new tmux pane, `cd`s into that directory, launches `claude`, and sends your task as the opening prompt.

## Telegram Commands

| Command | Description |
|---|---|
| `/start` | Show available commands |
| `/new <task>` | Open Claude in `~` and send the task |
| `/new /path/to/project <task>` | Open Claude in a specific folder and send the task |
| `/continue` | Send `continue` to all active Claude panes |
| `/continue <id\|name>` | Send `continue` to a specific pane |
| `/status` | Detailed list of all Claude panes (id, title, directory) |
| `/list` | Short list of Claude panes |
| `/capture <id\|name>` | Show last ~50 lines of output from a pane |
| `/kill <id\|name>` | Kill a Claude pane |

### Examples

```
/new ~/code/myapp refactor the auth module to use JWT
/new ~/code/api fix the rate limiting bug
/status
/capture %3
/capture refactor
/kill %3
/kill refactor
/continue
/continue %3
/continue refactor
```

### Pane matching

- If the argument starts with `%` it is treated as an exact pane ID (e.g. `%3`).
- Otherwise, a case-insensitive substring match is performed against pane titles.

## Important Notes

- The bot **must run inside an active tmux session** to create and manage panes.
- The `claude` CLI must be available on PATH.
- Only users listed in `AUTHORIZED_USERS` can issue commands; all others are silently ignored.
- Panes are automatically named using the first ~5 words of the task.
- If no path is given to `/new`, Claude opens in your home directory (`~`).
