# auot-chat-dc

A tiny Discord auto-chat AI bot. It replies via an LLM when you @mention it in a
server channel or send it a DM, and remembers the last few messages per channel.

## Setup

1. Create a Discord app + bot at <https://discord.com/developers/applications>,
   copy the **bot token**, and enable the **Message Content Intent** under
   *Bot → Privileged Gateway Intents*.
2. Invite the bot to your server with at least the `bot` scope and the
   `Send Messages` + `Read Message History` permissions.
3. Get an OpenAI API key from <https://platform.openai.com/api-keys>.

## Configure

```bash
cp .env.example .env
# edit .env and fill in DISCORD_TOKEN and OPENAI_API_KEY
```

Optional env vars:

- `OPENAI_MODEL` (default `gpt-4o-mini`)
- `SYSTEM_PROMPT` (bot persona)
- `HISTORY_LEN` (messages retained per channel, default `10`)

## Run

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python bot.py
```

## Usage

- In a server: `@YourBot hello!`
- In a DM: just message the bot directly.
