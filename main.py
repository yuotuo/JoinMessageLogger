import discord
from discord.ext import commands
import logging
from dotenv import load_dotenv
import os
import asyncio
import webserver

load_dotenv()
token = os.getenv('token')
if token:
    token = token.strip().strip('"').strip("'")

handler = logging.StreamHandler()
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix='!', intents=intents)

LOG_CHANNEL_ID = 885181972253659169
logged_messages = {}

@bot.event
async def on_ready():
    webserver.bot_status = "ok"
    print(f"Whats up, {bot.user.name}", flush=True)

@bot.event
async def on_raw_message_delete(payload):
    if payload.channel_id != LOG_CHANNEL_ID:
        return

    cached = logged_messages.pop(payload.message_id, None)
    if cached is None:
        cached_message = payload.cached_message
        if cached_message is None or cached_message.type != discord.MessageType.new_member:
            return
        cached = {
            "author": cached_message.author.mention,
            "author_id": cached_message.author.id,
            "username": cached_message.author.display_name,
            "content": cached_message.system_content,
        }

    channel = bot.get_channel(LOG_CHANNEL_ID)
    if channel is None:
        return

    content = cached["content"] or "*no text*"
    embed = discord.Embed(
        title=f"{cached['username']} attempted to delete their join message",
        description=content[:4096],
        colour=discord.Color.red(),
    )
    embed.add_field(name="Deleter's User ID", value=cached["author_id"], inline=True)
    # await asyncio.sleep(10)
    try:
        await channel.send(embed=embed)
    except discord.Forbidden:
        pass

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    if message.channel.id == LOG_CHANNEL_ID and message.type == discord.MessageType.new_member:
        logged_messages[message.id] = {
            "author": message.author.mention,
            "author_id": message.author.id,
            "username": message.author.display_name,
            "content": f"{message.author.mention}, your presence has been logged. Welcome!",
        }
    await bot.process_commands(message)

@bot.command()
async def hello(ctx):
    await ctx.send(f"Hello {ctx.author.mention}! Thanks for confirming that I am online")

def run_bot():
    if not token:
        webserver.bot_status = "missing token"
        raise SystemExit("token is not set")
    bot.run(token, log_handler=handler, log_level=logging.INFO)

if __name__ == "__main__":
    webserver.keep_alive()
    run_bot()
