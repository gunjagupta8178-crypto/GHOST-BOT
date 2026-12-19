import discord
from discord.ext import commands
import os, json
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("TOKEN")
intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

def load_settings():
    try:
        with open("settings.json", "r") as f:
            return json.load(f)
    except:
        return {}

def save_settings(data):
    with open("settings.json", "w") as f:
        json.dump(data, f, indent=4)

bot.load_settings = load_settings
bot.save_settings = save_settings

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} commands")
    except Exception as e:
        print(e)

async def main():
    async with bot:
        await bot.load_extension("cogs.verify")
        await bot.load_extension("cogs.welcome")
        await bot.load_extension("cogs.say")
        await bot.load_extension("cogs.autoresponder")
        await bot.load_extension("cogs.dm")
        await bot.load_extension("cogs.autorole")
        await bot.start(TOKEN)

import asyncio
asyncio.run(main())
