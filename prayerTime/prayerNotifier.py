from .prayerTimeService import *
from discord import Embed
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from discord.ext import commands
from datetime import datetime, timedelta
import asyncio
import discord

def groupZonesByState(zones):
    grouped = {}
    for zone in zones:
        try:
            
            state = zone["description"].split(":")[0].strip()
            
            if state not in grouped:
                grouped[state] = []
            grouped [state].append(zone)
        except Exception as e:
            print(f"⚠️ Failed to process zone {zone}: {e}")

    return grouped
        
        
async def clearChannel(channel):
    try:
        deleted = 0
        recent = []
        old = []
        
        # Fetchin current message in the channel 
        async for message in channel.history(limit=100):
            if(discord.utils.utcnow() - message.created_at).total_seconds() < 14 * 24 * 3600:
                recent.append(message)
            else: 
                old.append(message)
        
        # Bulk Delete Recent Message below 14 days 
        if recent:
            await channel.delete_messages(recent)
            deleted += len(recent)
            
        for msg in old:
            await msg.delete()
            deleted += 1
            await asyncio.sleep(1)
        
        print(f"🗑️ Deleted {deleted} messages from channel")

    except Exception as e:
        print(f"⚠️ Failed to clear channel: {e}")
        

async def sendPrayerTimes(channel, zones):
    await clearChannel(channel);
    
    groupedZones = groupZonesByState(zones)
    today = datetime.now().strftime("%A, %d %B %Y")
    
    print(f"Sending prayer times for {today}")
    
    headerEmbed = discord.Embed(
        title= "🕌 Waktu Solat Malaysia",
        description = f"**{today}**",
        color = 0x2ECC71
    )
    
    headerEmbed.set_footer(text= "Format: 24 jam • Sumber: JAKIM e-Solat") 
    await channel.send(embed=headerEmbed)
    

    
    for state, state_zones in groupedZones.items():
        
        state_description = ""
        
        for zone in state_zones:
            data = await getTodayPrayerTimes(zone["code"])
            
            if not data:
                    print(f"⚠️ No data returned for zone {zone['code']}")
                    continue
                
            if 'prayer' not in data:
                print(f"⚠️ Missing prayer times for zone {zone['code']}")
                continue
            
            prayer = data["prayer"]
            area = zone["description"].split(":")[1].strip() if ":" in zone["description"] else zone["code"]

            # Remove seconds: take only HH:MM
            fajr = prayer["fajr"][:5]
            dhuhr = prayer["dhuhr"][:5]
            asr = prayer["asr"][:5]
            maghrib = prayer["maghrib"][:5]
            isha = prayer["isha"][:5]

            state_description += f"**{zone['code']}** • {area}\n"
            state_description += f"🌅 {fajr}   ☀️ {dhuhr}   🌤️ {asr}   🌆 {maghrib}   🌙 {isha}\n\n"
            
        if state_description:
            embed = discord.Embed(
            title=f"📍 {state}",
            description=state_description.strip(),
            color=0x3498DB
        )
        
        try:
            await channel.send(embed=embed)
            print("✅ Prayer times sent successfully")
        except Exception as e:
            print(f"⚠️ Failed to send prayer times embed: {e}")
    else:
        print("⚠️ No prayer times to send.")
    
async def start_prayer_notifier(bot: commands.Bot, channel_ids, test_mode: bool = False):

    if not isinstance(channel_ids, list):
        channel_ids = [channel_ids]
    
    zones = await getAllZones()
    
    if not zones:
        print("❌ No zones available")
        return
    
    scheduler = AsyncIOScheduler(timezone="Asia/Kuala_Lumpur")
    
    async def notify_all_channels():
        for channel_id in channel_ids:
            try:
                channel = bot.get_channel(channel_id)
                if channel is None:
                    channel = await bot.fetch_channel(channel_id)
                    if channel:
                        await sendPrayerTimes(channel, zones)
                        print(f"✅ Sent prayer times to {getattr(channel.guild, 'name', 'DM')} ({channel_id})")
                    else:
                        print(f"❌ Channel not found: {channel_id}")
            except Exception as error:
                print(f"⚠️ Failed to send to {channel_id}: {error}")
                
    if test_mode:
        run_time = datetime.now() + timedelta(seconds=10)
        scheduler.add_job(notify_all_channels, trigger="date", run_date = run_time)
        print("✅ Test mode: Prayer times will be sent in 10 seconds")
    else: 
        trigger = CronTrigger(hour=0, minute=0)
        scheduler.add_job(notify_all_channels, trigger=trigger)
        print("✅ Prayer times scheduled for 12:00 AM (midnight) daily")
        
    scheduler.start()