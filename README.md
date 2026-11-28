# Telegram Channel Search Bot

A bot that finds files in a private Telegram channel by name. A user sends
`vale` and the bot sends back the matching post.

## How it works

1. The bot is an admin of the destination channel and indexes new posts.
2. The Telethon account running `copier.py` scans the destination channel's
  existing history at startup and adds file names (or captions) and message
  IDs to the same SQLite database (`posts.db`). This lets a replacement bot
  search older files even though bots cannot read channel history.
3. When a user sends a name, the bot searches the index and copies up to five
  matching posts to the user.

## Setup

1. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env` and fill in the values:

   ```bash
   cp .env.example .env
   ```

   - `BOT_TOKEN`: create a bot with [@BotFather](https://t.me/BotFather).
   - `CHANNEL_ID`: numeric ID of the destination private channel.
   - `TELEGRAM_API_ID` and `TELEGRAM_API_HASH`: from
     [my.telegram.org](https://my.telegram.org).
   - `SOURCE_CHANNEL_ID`: numeric ID of the source channel.

   Do not commit `.env` or Telegram `.session` files.

3. Add the bot to the destination channel as an administrator.
4. Run the two processes in separate terminals:

   ```bash
   python bot.py
   ```

   ```bash
   python copier.py
   ```

   The first `copier.py` run will ask for the account phone number and
   login code.

## Usage

- Upload files to the source channel as **File (document)**, not as Photo.
  Photos lose their file name, so `vale.jpg` cannot be found unless it is
  included in the caption.
- In a chat with the bot, send the file name or part of it directly:

  ```text
  vale
  ```

  Search is partial and case-insensitive, and returns up to five matches.

## Notes

- Keep both processes running while you upload. `copier.py` backfills the
  destination channel on startup, so it can repopulate the index after a bot
  replacement as long as it uses the same `DATABASE_PATH`.
- The Telethon account must be able to access the destination channel for
  history backfill. Do not delete `posts.db` unless a full re-index is wanted.
- The `.env.example` file contains placeholders only.
- Restricting forwarding or saving content in Telegram may prevent copies
  from being delivered.
