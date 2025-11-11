import os
import json
import aiohttp
import asyncio
from dotenv import load_dotenv

load_dotenv()

bridge_url = os.getenv("BRIDGE_BASE_URL")
print(bridge_url)

async def getTodayPrayerTimes(zone: str):
    prayerUrl= f"{bridge_url}/fetchSolat?zone={zone}"
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(prayerUrl) as response:
                data = await response.json()
                
                # print(f"Raw response data for zone {zone}: {json.dumps(data, indent=2)}")
                
                if "prayerTime" not in data or not isinstance(data["prayerTime"], list):
                    raise ValueError("Invalid response from BridgeUrl")
                return{"zone": zone, "prayer": data["prayerTime"][0]}
    except Exception as e:
        print(f"❌ Failed to fetch zone {zone}: {e}")
        return None

async def getAllZones():
    all_zones = f"https://api.waktusolat.app/zones"
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(all_zones) as response:
                data = await response.json()
                
                if  not isinstance(data, list):
                    raise ValueError("Invalid response format!")
                
                zones = [
                    {
                        "code": zone.get("jakimCode", "Unknown"),
                        "description": f"{zone.get('negeri', 'Unknown')}: {zone.get('daerah', 'Unknown')}"
                    }
                    for zone in data
                ]
                
                return zones
    
    except (aiohttp.ClientError, asyncio.TimeoutError) as e:
        print(f"Network error: {e}")
    except ValueError as e:
        print(f"Data error: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")
    
    return None  # fallback in case of error
                