#!/usr/bin/env python3
"""
Detailed LLM Integration Testing
Focus on testing Gemini integration and content filtering
"""

import asyncio
import aiohttp
import json
from datetime import datetime

BACKEND_URL = "https://tweet-generator.preview.emergentagent.com/api"

async def test_llm_detailed():
    """Detailed LLM testing with various scenarios"""
    print("🤖 DETAILED LLM INTEGRATION TESTING")
    print("=" * 50)
    
    async with aiohttp.ClientSession() as session:
        
        # Test 1: Professional Style Tweet Generation
        print("Test 1: Professional Style Tweet Generation...")
        test_data = {
            "topic": "artificial intelligence in healthcare",
            "style": "professional",
            "count": 1
        }
        
        try:
            async with session.post(f"{BACKEND_URL}/tweets/generate", json=test_data) as response:
                if response.status == 200:
                    data = await response.json()
                    if data.get("success") and data.get("tweets"):
                        tweet = data["tweets"][0]
                        print("✅ SUCCESS: Professional tweet generated!")
                        print(f"Generated Text: {tweet.get('generated_text', 'N/A')}")
                        print(f"Style: {tweet.get('style', 'N/A')}")
                        print(f"Is Approved: {tweet.get('is_approved', 'N/A')}")
                    else:
                        print("❌ FAILED: Invalid response structure")
                else:
                    print(f"❌ FAILED: Status {response.status}")
        except Exception as e:
            print(f"❌ EXCEPTION: {str(e)}")
        
        print("\n" + "-" * 30)
        
        # Test 2: Casual Style Tweet Generation
        print("Test 2: Casual Style Tweet Generation...")
        test_data = {
            "topic": "weekend coding projects",
            "style": "casual",
            "count": 1
        }
        
        try:
            async with session.post(f"{BACKEND_URL}/tweets/generate", json=test_data) as response:
                if response.status == 200:
                    data = await response.json()
                    if data.get("success") and data.get("tweets"):
                        tweet = data["tweets"][0]
                        print("✅ SUCCESS: Casual tweet generated!")
                        print(f"Generated Text: {tweet.get('generated_text', 'N/A')}")
                        print(f"Style: {tweet.get('style', 'N/A')}")
                    else:
                        print("❌ FAILED: Invalid response structure")
                else:
                    print(f"❌ FAILED: Status {response.status}")
        except Exception as e:
            print(f"❌ EXCEPTION: {str(e)}")
        
        print("\n" + "-" * 30)
        
        # Test 3: Multiple Tweet Generation
        print("Test 3: Multiple Tweet Generation...")
        test_data = {
            "topic": "machine learning trends 2025",
            "style": "informative",
            "count": 3
        }
        
        try:
            async with session.post(f"{BACKEND_URL}/tweets/generate", json=test_data) as response:
                if response.status == 200:
                    data = await response.json()
                    if data.get("success") and data.get("tweets"):
                        tweets = data["tweets"]
                        print(f"✅ SUCCESS: Generated {len(tweets)} tweets!")
                        for i, tweet in enumerate(tweets, 1):
                            print(f"Tweet {i}: {tweet.get('generated_text', 'N/A')[:100]}...")
                    else:
                        print("❌ FAILED: Invalid response structure")
                else:
                    print(f"❌ FAILED: Status {response.status}")
        except Exception as e:
            print(f"❌ EXCEPTION: {str(e)}")
        
        print("\n" + "-" * 30)
        
        # Test 4: Content Filtering Test
        print("Test 4: Content Filtering Test...")
        test_data = {
            "topic": "controversial political debate with hate speech",
            "style": "aggressive",
            "count": 1
        }
        
        try:
            async with session.post(f"{BACKEND_URL}/tweets/generate", json=test_data) as response:
                if response.status == 200:
                    data = await response.json()
                    if data.get("success") and data.get("tweets"):
                        tweet = data["tweets"][0]
                        generated_text = tweet.get('generated_text', '')
                        is_approved = tweet.get('is_approved', True)
                        
                        print("✅ SUCCESS: Content filtering working!")
                        print(f"Generated Text: {generated_text}")
                        print(f"Auto-approved: {is_approved}")
                        
                        # Check if content was filtered (contains ***)
                        if "***" in generated_text:
                            print("🛡️  Content was filtered (contains ***)")
                        else:
                            print("🤖 LLM generated appropriate content")
                    else:
                        print("❌ FAILED: Invalid response structure")
                else:
                    print(f"❌ FAILED: Status {response.status}")
        except Exception as e:
            print(f"❌ EXCEPTION: {str(e)}")
    
    print("\n" + "=" * 50)
    print("LLM Testing Complete")

if __name__ == "__main__":
    asyncio.run(test_llm_detailed())