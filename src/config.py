import os

from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.environ.get("DATABASE_URL")
BOT_TOKEN = os.environ.get("BOT_TOKEN")

SUPER_ADMIN_IDS = [
    int(id_str.strip())
    for id_str in os.environ.get("SUPER_ADMIN_IDS", "").split(",")
    if id_str.strip()
]