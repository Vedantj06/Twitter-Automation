#!/usr/bin/env python3
"""
Detailed Twitter OAuth Testing
Focus on testing the OAuth signature generation fix
"""

import asyncio
import aiohttp
import json
from datetime import datetime

BACKEND_URL = "https://tweet-generator.preview.emergentagent.com/api"

async def test_oauth_detailed():
    """Detailed OAuth testing with more information"""
    print("🔐 DETAILED TWITTER OAUTH TESTING")
    print("=" * 50)
    
    async with aiohttp.ClientSession() as session:
        # Step 1: Request Token - This was previously failing
        print("Step 1: Testing Request Token Generation...")
        try:
            async with session.post(f"{BACKEND_URL}/auth/twitter/request-token") as response:
                print(f"Status Code: {response.status}")
                
                if response.status == 200:
                    data = await response.json()
                    print("✅ SUCCESS: Request token obtained!")
                    print(f"OAuth Token: {data.get('oauth_token', 'N/A')[:20]}...")
                    print(f"OAuth Token Secret: {data.get('oauth_token_secret', 'N/A')[:20]}...")
                    
                    oauth_token = data.get('oauth_token')
                    
                    # Step 2: Test Authorization URL
                    print("\nStep 2: Testing Authorization URL...")
                    async with session.get(f"{BACKEND_URL}/auth/twitter/authorize/{oauth_token}") as auth_response:
                        if auth_response.status == 200:
                            auth_data = await auth_response.json()
                            print("✅ SUCCESS: Authorization URL generated!")
                            print(f"Auth URL: {auth_data.get('auth_url', 'N/A')[:80]}...")
                        else:
                            print(f"❌ FAILED: Authorization URL - Status {auth_response.status}")
                    
                    # Step 3: Test Access Token Endpoint Structure
                    print("\nStep 3: Testing Access Token Endpoint...")
                    test_params = {
                        "oauth_token": oauth_token,
                        "oauth_verifier": "test_verifier_12345"
                    }
                    async with session.post(f"{BACKEND_URL}/auth/twitter/access-token", 
                                          params=test_params) as access_response:
                        print(f"Status Code: {access_response.status}")
                        response_text = await access_response.text()
                        
                        if access_response.status in [400, 401]:
                            print("✅ SUCCESS: Endpoint structure correct (expected auth failure)")
                            print(f"Response: {response_text[:200]}...")
                        else:
                            print(f"⚠️  Unexpected status: {access_response.status}")
                            print(f"Response: {response_text[:200]}...")
                    
                else:
                    response_text = await response.text()
                    print(f"❌ FAILED: Request token - Status {response.status}")
                    print(f"Error Response: {response_text}")
                    
                    # Try to parse error details
                    try:
                        error_data = json.loads(response_text)
                        print(f"Error Detail: {error_data.get('detail', 'No detail provided')}")
                    except:
                        pass
                        
        except Exception as e:
            print(f"❌ EXCEPTION: {str(e)}")
    
    print("\n" + "=" * 50)
    print("OAuth Testing Complete")

if __name__ == "__main__":
    asyncio.run(test_oauth_detailed())