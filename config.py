import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN: str = os.environ["TELEGRAM_BOT_TOKEN"]

_raw_users = os.environ.get("AUTHORIZED_USERS", "")
AUTHORIZED_USERS: set[int] = {
    int(uid.strip()) for uid in _raw_users.split(",") if uid.strip()
}
