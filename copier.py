"""
Forwards files from another channel into your private channel.

Runs as YOUR Telegram account (not the bot), which must access both the
source channel and the destination channel being indexed.

Setup:
  1. Get API_ID and API_HASH at https://my.telegram.org (API development tools)
  2. Copy .env.example to .env and fill in the values
  3. python copier.py   (first run asks for your phone number and login code)

Run it together with bot.py. The bot indexes every forwarded file because
it arrives in your private channel as a new post.
"""
import asyncio
import os
import sqlite3
from pathlib import Path

from dotenv import load_dotenv
from telethon import TelegramClient, events

load_dotenv()

API_ID = int(os.environ["TELEGRAM_API_ID"])
API_HASH = os.environ["TELEGRAM_API_HASH"]
SOURCE = int(os.environ["SOURCE_CHANNEL_ID"])
TARGET = int(os.environ["CHANNEL_ID"])
DATABASE = os.getenv("DATABASE_PATH", "posts.db")

STATE = Path(os.getenv("LAST_ID_PATH", "last_id.txt"))
SESSION = os.getenv("TELEGRAM_SESSION", "copier")
client = TelegramClient(SESSION, API_ID, API_HASH)


def get_last_id() -> int:
    return int(STATE.read_text()) if STATE.exists() else 0


def save_last_id(message_id: int) -> None:
    STATE.write_text(str(max(message_id, get_last_id())))


async def forward(msg) -> None:
    if msg.document:
        await client.forward_messages(TARGET, msg)
        await asyncio.sleep(2)
    save_last_id(msg.id)


async def backfill_index() -> None:
    db = sqlite3.connect(DATABASE)
    db.execute(
        "CREATE TABLE IF NOT EXISTS posts (message_id INTEGER PRIMARY KEY, name TEXT)"
    )
    batch = []
    indexed = 0

    try:
        async for msg in client.iter_messages(TARGET):
            name = (
                msg.file.name if msg.document and msg.file else None
            ) or msg.message or ""
            if name:
                batch.append((msg.id, name.lower()))

            if len(batch) >= 500:
                db.executemany("INSERT OR REPLACE INTO posts VALUES (?, ?)", batch)
                db.commit()
                indexed += len(batch)
                batch.clear()

        if batch:
            db.executemany("INSERT OR REPLACE INTO posts VALUES (?, ?)", batch)
            db.commit()
            indexed += len(batch)
    finally:
        db.close()

    print(f"Indexed {indexed} existing channel posts.")


@client.on(events.NewMessage(chats=SOURCE))
async def on_new_post(event):
    await forward(event.message)


async def main():
    await client.start()
    await client.get_dialogs()
    await backfill_index()

    async for msg in client.iter_messages(SOURCE, min_id=get_last_id(), reverse=True):
        await forward(msg)

    print("Backfill done, watching for new posts...")
    await client.run_until_disconnected()


if __name__ == "__main__":
    asyncio.run(main())