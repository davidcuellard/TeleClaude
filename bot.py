import logging
from functools import wraps

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

import config
import tmux_utils

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


def require_auth(func):
    @wraps(func)
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id if update.effective_user else None
        if user_id not in config.AUTHORIZED_USERS:
            logger.warning("Unauthorized access attempt by user_id=%s", user_id)
            return
        return await func(update, context)
    return wrapper


@require_auth
async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = (
        "TeleClaude running.\n\n"
        "/continue [id|name] — resume all Claude panes, or a specific one\n"
        "/new [/path] <task> — start Claude with a task\n"
        "/status — list Claude panes (detailed)\n"
        "/list — list Claude panes (short)\n"
        "/capture <id|name> — show pane output\n"
        "/kill <id|name> — kill a pane"
    )
    await update.message.reply_text(text)


@require_auth
async def cmd_continue(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    identifier = " ".join(context.args) if context.args else ""
    if identifier:
        pane = tmux_utils.resolve_pane(identifier)
        if not pane:
            await update.message.reply_text(f"No Claude pane matching '{identifier}'.")
            return
        tmux_utils.send_to_pane(pane["pane_id"], "continue")
        await update.message.reply_text(f"Sent 'continue' to {pane['pane_id']} ({pane['title']}).")
    else:
        panes = tmux_utils.list_claude_panes()
        if not panes:
            await update.message.reply_text("No Claude panes found.")
            return
        for pane in panes:
            tmux_utils.send_to_pane(pane["pane_id"], "continue")
        await update.message.reply_text(f"Sent 'continue' to {len(panes)} pane(s).")


@require_auth
async def cmd_new(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    args = context.args or []
    if not args:
        await update.message.reply_text(
            "Usage:\n"
            "  /new <task>\n"
            "  /new /path/to/project <task>"
        )
        return

    # If first arg looks like a path, treat it as the working directory
    if args[0].startswith("/") or args[0].startswith("~"):
        cwd = args[0]
        task = " ".join(args[1:])
    else:
        cwd = None
        task = " ".join(args)

    if not task:
        await update.message.reply_text("Please provide a task description after the path.")
        return

    try:
        pane = tmux_utils.create_pane(task, cwd=cwd)
        await update.message.reply_text(
            f"Created pane {pane['pane_id']} — {pane['title']}\n"
            f"Directory: {pane['cwd']}"
        )
    except Exception as e:
        logger.exception("Failed to create pane")
        await update.message.reply_text(f"Error: {e}")


@require_auth
async def cmd_status(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    panes = tmux_utils.list_claude_panes()
    if not panes:
        await update.message.reply_text("No Claude panes found.")
        return
    lines = ["Claude panes:"]
    for p in panes:
        lines.append(f"  {p['pane_id']}  [{p['command']}]  {p['title'] or '(no title)'}")
    await update.message.reply_text("\n".join(lines))


@require_auth
async def cmd_list(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    panes = tmux_utils.list_claude_panes()
    if not panes:
        await update.message.reply_text("No Claude panes.")
        return
    lines = [f"{p['pane_id']}  {p['title'] or '(no title)'}" for p in panes]
    await update.message.reply_text("\n".join(lines))


@require_auth
async def cmd_capture(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    identifier = " ".join(context.args) if context.args else ""
    if not identifier:
        await update.message.reply_text("Usage: /capture <pane_id or name>")
        return
    pane = tmux_utils.resolve_pane(identifier)
    if not pane:
        await update.message.reply_text(f"No Claude pane matching '{identifier}'.")
        return
    output = tmux_utils.capture_pane(pane["pane_id"])
    text = f"Output from {pane['pane_id']} ({pane['title']}):\n```\n{output}\n```"
    await update.message.reply_text(text, parse_mode="Markdown")


@require_auth
async def cmd_kill(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    identifier = " ".join(context.args) if context.args else ""
    if not identifier:
        await update.message.reply_text("Usage: /kill <pane_id or name>")
        return
    pane = tmux_utils.resolve_pane(identifier)
    if not pane:
        await update.message.reply_text(f"No Claude pane matching '{identifier}'.")
        return
    tmux_utils.kill_pane(pane["pane_id"])
    await update.message.reply_text(
        f"Killed pane {pane['pane_id']} ({pane['title']})."
    )


def main() -> None:
    app = Application.builder().token(config.BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("continue", cmd_continue))
    app.add_handler(CommandHandler("new", cmd_new))
    app.add_handler(CommandHandler("status", cmd_status))
    app.add_handler(CommandHandler("list", cmd_list))
    app.add_handler(CommandHandler("capture", cmd_capture))
    app.add_handler(CommandHandler("kill", cmd_kill))
    logger.info("TeleClaude starting…")
    app.run_polling()


if __name__ == "__main__":
    main()
