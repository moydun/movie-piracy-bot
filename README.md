# Telegram Channel Search Bot

A bot that finds files in a private Telegram channel by name. A user sends
`/search vale` and the bot sends back the post with `vale.jpg`.

## How it works

1. The bot is an admin of your channel and receives every new post.
2. For each post it saves the file name (or caption) and the message ID
   in a local SQLite database (`posts.db`).
3. On `/search <name>` it looks the name up and copies the matching
   post(s) to the user.

Telegram bots cannot read channel history, so only posts made **after**
the bot has been added are indexed.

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
- In a chat with the bot, send:

  ```text
  /search vale
  ```

  Search is partial and case-insensitive, and returns up to five matches.

## Notes

- Keep the bot running while you upload. Telegram may drop missed updates
  if it is offline for too long.
- Do not delete `posts.db`; it records which file name belongs to each
  Telegram message.
- The `.env.example` file contains placeholders only.
- Restricting forwarding or saving content in Telegram may prevent copies
  from being delivered.
