import os
import discord
from prayerTime import prayerNotifier
from dotenv import load_dotenv
from discord.ext import commands

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
ROSTZZ_PRAYER = os.getenv("PRAYER_CHANNEL_ID")
CS1101B = os.getenv("PRAYER_CHANNEL_ID_2")

intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.guild_messages = True

bot = commands.Bot(command_prefix= "!", intents=intents)

@bot.event
async def on_ready():
    print(f"✅ Logged in as {bot.user}")

    await prayerNotifier.start_prayer_notifier(bot, [ROSTZZ_PRAYER, CS1101B ], False )
    
bot.run(TOKEN)
