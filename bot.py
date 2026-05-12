"""Auto-chat AI Discord bot.

Replies via an LLM when the bot is @mentioned in a guild channel or
messaged directly. Keeps a short rolling history per channel.
"""

from __future__ import annotations

import os
from collections import defaultdict, deque
from typing import Deque, Dict

import discord
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

DISCORD_TOKEN = os.environ["DISCORD_TOKEN"]
OPENAI_API_KEY = os.environ["OPENAI_API_KEY"]
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
SYSTEM_PROMPT = os.getenv(
    "SYSTEM_PROMPT",
    "You are a friendly Discord assistant. Keep replies concise.",
)
HISTORY_LEN = int(os.getenv("HISTORY_LEN", "10"))

client_ai = OpenAI(api_key=OPENAI_API_KEY)

intents = discord.Intents.default()
intents.message_content = True
bot = discord.Client(intents=intents)

# channel_id -> rolling deque of {"role": "user"|"assistant", "content": str}
history: Dict[int, Deque[dict]] = defaultdict(lambda: deque(maxlen=HISTORY_LEN))


def should_reply(message: discord.Message) -> bool:
    if message.author == bot.user or message.author.bot:
        return False
    if isinstance(message.channel, discord.DMChannel):
        return True
    return bot.user in message.mentions


async def generate_reply(channel_id: int, user_text: str) -> str:
    history[channel_id].append({"role": "user", "content": user_text})
    messages = [{"role": "system", "content": SYSTEM_PROMPT}, *history[channel_id]]
    resp = client_ai.chat.completions.create(model=MODEL, messages=messages)
    reply = (resp.choices[0].message.content or "").strip()
    history[channel_id].append({"role": "assistant", "content": reply})
    return reply or "(no response)"


@bot.event
async def on_ready() -> None:
    print(f"Logged in as {bot.user} (id={bot.user.id})")


@bot.event
async def on_message(message: discord.Message) -> None:
    if not should_reply(message):
        return
    content = message.content
    if bot.user in message.mentions:
        content = content.replace(f"<@{bot.user.id}>", "").strip()
    if not content:
        return
    async with message.channel.typing():
        try:
            reply = await generate_reply(message.channel.id, content)
        except Exception as e:  # noqa: BLE001
            reply = f"Error: {e}"
    # Discord has a 2000-char message limit
    await message.reply(reply[:1990])


if __name__ == "__main__":
    bot.run(DISCORD_TOKEN)
