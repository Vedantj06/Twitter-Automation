#!/usr/bin/env python3
"""
Debug Twitter API Integration
"""

import asyncio
import aiohttp
import json

BACKEND_URL = "https://tweet-generator.preview.emergentagent.com/api"

async def debug_twitter_oauth():
    """Debug Twitter OAuth request"""
    async with aiohttp.ClientSession() as session:
        try:
            print("Testing Twitter OAuth request token endpoint...")
            async with session.post(f"{BACKEND_URL}/auth/twitter/request-token") as response:
                print(f"Status: {response.status}")
                print(f"Headers: {dict(response.headers)}")
                
                if response.content_type == 'application/json':
                    data = await response.json()
                    print(f"JSON Response: {json.dumps(data, indent=2)}")
                else:
                    text = await response.text()
                    print(f"Text Response: {text}")
                    
        except Exception as e:
            print(f"Error: {str(e)}")

if __name__ == "__main__":
    asyncio.run(debug_twitter_oauth())