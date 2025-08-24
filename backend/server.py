from fastapi import FastAPI, APIRouter, HTTPException, Request, BackgroundTasks
from fastapi.responses import RedirectResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timezone
import aiohttp
import asyncio
import re
import json
from urllib.parse import urlencode, parse_qsl
import hashlib
import hmac
import base64
import secrets
import time
from emergentintegrations.llm.chat import LlmChat, UserMessage

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Twitter API Configuration
TWITTER_API_KEY = os.environ.get('TWITTER_API_KEY')
TWITTER_API_SECRET = os.environ.get('TWITTER_API_SECRET')
EMERGENT_LLM_KEY = os.environ.get('EMERGENT_LLM_KEY')

# Content filtering - list of abusive/aggressive words to filter out
ABUSIVE_WORDS = [
    'hate', 'stupid', 'idiot', 'moron', 'dumb', 'kill', 'die', 'death', 
    'murder', 'violence', 'abuse', 'harass', 'threat', 'bomb', 'terror',
    'racist', 'sexist', 'homophobic', 'transphobic', 'bigot', 'nazi',
    'fascist', 'scam', 'fraud', 'lie', 'liar', 'fake news', 'conspiracy'
]

# Models
class Tweet(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    tweet_id: Optional[str] = None
    text: str
    author: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    source: str = "extracted"  # "extracted" or "generated"
    sentiment: Optional[str] = None
    is_filtered: bool = False
    posted_to_twitter: bool = False

class TweetCreate(BaseModel):
    text: str
    author: Optional[str] = None
    source: str = "extracted"

class GeneratedTweet(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    original_tweets: List[str]
    generated_text: str
    style: str = "formal"
    is_approved: bool = False
    posted: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class TweetGenerationRequest(BaseModel):
    topic: str
    style: str = "formal"
    count: int = 1

class UserAuth(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    twitter_user_id: Optional[str] = None
    username: Optional[str] = None
    access_token: Optional[str] = None
    access_token_secret: Optional[str] = None
    is_authenticated: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class AnalyticsData(BaseModel):
    total_tweets_extracted: int
    total_tweets_generated: int
    total_tweets_posted: int
    trending_topics: List[str]
    sentiment_distribution: Dict[str, int]

# Twitter OAuth 1.0a Helper Functions
def percent_encode(string):
    """Percent encode string according to OAuth 1.0a spec"""
    if string is None:
        return ""
    # Convert to string if not already
    string = str(string)
    # Encode using quote_plus and then replace + with %20 and fix other chars
    encoded = ""
    for char in string:
        if char in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~":
            encoded += char
        else:
            encoded += "%" + format(ord(char), '02X')
    return encoded

def generate_signature(method: str, url: str, params: dict, consumer_secret: str, token_secret: str = ""):
    """Generate OAuth 1.0a signature with proper percent encoding"""
    # Percent encode all parameters
    encoded_params = {}
    for key, value in params.items():
        encoded_key = percent_encode(key)
        encoded_value = percent_encode(value)
        encoded_params[encoded_key] = encoded_value
    
    # Sort parameters by key
    sorted_params = sorted(encoded_params.items())
    
    # Create parameter string
    param_string = "&".join([f"{k}={v}" for k, v in sorted_params])
    
    # Percent encode the components
    encoded_method = percent_encode(method.upper())
    encoded_url = percent_encode(url)
    encoded_param_string = percent_encode(param_string)
    
    # Create signature base string
    signature_base = f"{encoded_method}&{encoded_url}&{encoded_param_string}"
    
    # Create signing key
    encoded_consumer_secret = percent_encode(consumer_secret)
    encoded_token_secret = percent_encode(token_secret)
    signing_key = f"{encoded_consumer_secret}&{encoded_token_secret}"
    
    # Generate signature
    signature = base64.b64encode(
        hmac.new(signing_key.encode(), signature_base.encode(), hashlib.sha1).digest()
    ).decode()
    
    return signature

async def make_twitter_request(url: str, method: str = "GET", data: dict = None, auth_token: str = None, auth_secret: str = None):
    """Make authenticated request to Twitter API"""
    if not TWITTER_API_KEY or not TWITTER_API_SECRET:
        raise HTTPException(status_code=500, detail="Twitter API keys not configured")
    
    # OAuth parameters
    oauth_params = {
        'oauth_consumer_key': TWITTER_API_KEY,
        'oauth_nonce': secrets.token_hex(16),
        'oauth_signature_method': 'HMAC-SHA1',
        'oauth_timestamp': str(int(time.time())),
        'oauth_version': '1.0'
    }
    
    if auth_token:
        oauth_params['oauth_token'] = auth_token
    
    # Combine with request data for signature generation
    all_params = oauth_params.copy()
    if data and method.upper() == "POST":
        all_params.update(data)
    
    # Generate signature
    signature = generate_signature(method, url, all_params, TWITTER_API_SECRET, auth_secret or "")
    oauth_params['oauth_signature'] = signature
    
    # Create authorization header
    auth_header_parts = []
    for key, value in oauth_params.items():
        encoded_key = percent_encode(key)
        encoded_value = percent_encode(value)
        auth_header_parts.append(f'{encoded_key}="{encoded_value}"')
    
    auth_header = 'OAuth ' + ', '.join(auth_header_parts)
    
    headers = {
        'Authorization': auth_header,
        'Content-Type': 'application/x-www-form-urlencoded'
    }
    
    async with aiohttp.ClientSession() as session:
        try:
            if method.upper() == "POST":
                form_data = ""
                if data:
                    form_data = "&".join([f"{percent_encode(k)}={percent_encode(v)}" for k, v in data.items()])
                
                async with session.post(url, data=form_data, headers=headers) as response:
                    response_text = await response.text()
                    if response.status == 200:
                        # Try to parse as JSON, but handle plain text responses
                        try:
                            return json.loads(response_text)
                        except json.JSONDecodeError:
                            # Parse query string response (like request_token response)
                            parsed = {}
                            for pair in response_text.split('&'):
                                if '=' in pair:
                                    key, value = pair.split('=', 1)
                                    parsed[key] = value
                            return parsed
                    else:
                        raise HTTPException(status_code=response.status, detail=f"Twitter API error: {response_text}")
            else:
                async with session.get(url, headers=headers) as response:
                    response_text = await response.text()
                    if response.status == 200:
                        return json.loads(response_text)
                    else:
                        raise HTTPException(status_code=response.status, detail=f"Twitter API error: {response_text}")
        except aiohttp.ClientError as e:
            raise HTTPException(status_code=500, detail=f"Network error: {str(e)}")
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Request error: {str(e)}")

# Content filtering function
def filter_abusive_content(text: str) -> tuple[str, bool]:
    """Filter out abusive/aggressive words and return cleaned text with flag"""
    original_text = text
    is_filtered = False
    
    for word in ABUSIVE_WORDS:
        pattern = r'\b' + re.escape(word) + r'\b'
        if re.search(pattern, text, re.IGNORECASE):
            text = re.sub(pattern, '***', text, flags=re.IGNORECASE)
            is_filtered = True
    
    return text, is_filtered

# LLM Integration for Tweet Generation
async def generate_tweet_with_llm(topic: str, style: str = "formal", source_tweets: List[str] = None):
    """Generate tweet using Gemini LLM"""
    if not EMERGENT_LLM_KEY:
        raise HTTPException(status_code=500, detail="LLM API key not configured")
    
    # Create system message for tweet generation
    system_message = f"""You are a professional social media content creator. Generate high-quality, engaging tweets in a {style} style.

Guidelines:
1. Keep tweets under 280 characters
2. Use professional, respectful language
3. Avoid controversial, offensive, or abusive content
4. Make content engaging but appropriate
5. If analyzing source tweets, extract key insights and trends
6. Focus on valuable, informative content

Style: {style}
Topic: {topic}"""

    # Prepare user message
    if source_tweets:
        user_text = f"Based on these source tweets about '{topic}', generate a new, original tweet:\n\n"
        user_text += "\n".join([f"- {tweet}" for tweet in source_tweets[:5]])  # Limit to 5 tweets
        user_text += f"\n\nGenerate 1 original tweet in {style} style about this topic."
    else:
        user_text = f"Generate 1 engaging tweet about '{topic}' in {style} style."

    try:
        # Initialize LLM chat
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=f"tweet_gen_{uuid.uuid4()}",
            system_message=system_message
        ).with_model("gemini", "gemini-2.0-flash")

        # Create user message
        user_message = UserMessage(text=user_text)
        
        # Generate response
        response = await chat.send_message(user_message)
        
        # Clean and filter the response
        generated_text = response.strip()
        filtered_text, is_filtered = filter_abusive_content(generated_text)
        
        return filtered_text, is_filtered
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Tweet generation failed: {str(e)}")

# API Routes

@api_router.get("/")
async def root():
    return {"message": "Twitter Automation System API", "status": "running"}

# Authentication Routes
@api_router.post("/auth/twitter/request-token")
async def request_twitter_token():
    """Step 1: Get request token from Twitter"""
    try:
        url = "https://api.twitter.com/oauth/request_token"
        data = {"oauth_callback": "oob"}  # Out-of-band for PIN-based auth
        response = await make_twitter_request(url, "POST", data)
        
        if 'oauth_token' in response and 'oauth_token_secret' in response:
            return {
                "oauth_token": response['oauth_token'],
                "oauth_token_secret": response['oauth_token_secret']
            }
        else:
            raise HTTPException(status_code=400, detail="Failed to get request token from Twitter")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Twitter authentication error: {str(e)}")

@api_router.get("/auth/twitter/authorize/{token}")
async def get_twitter_auth_url(token: str):
    """Step 2: Get authorization URL"""
    auth_url = f"https://api.twitter.com/oauth/authorize?oauth_token={token}"
    return {"auth_url": auth_url}

@api_router.post("/auth/twitter/access-token")
async def get_twitter_access_token(oauth_token: str, oauth_verifier: str):
    """Step 3: Exchange request token for access token"""
    try:
        url = "https://api.twitter.com/oauth/access_token"
        data = {
            "oauth_verifier": oauth_verifier
        }
        
        response = await make_twitter_request(url, "POST", data, oauth_token, "")
        
        if 'oauth_token' in response and 'oauth_token_secret' in response:
            # Store user authentication
            user_auth = UserAuth(
                twitter_user_id=response.get('user_id'),
                username=response.get('screen_name'),
                access_token=response['oauth_token'],
                access_token_secret=response['oauth_token_secret'],
                is_authenticated=True
            )
            
            await db.user_auth.insert_one(user_auth.dict())
            
            return {
                "success": True,
                "user": {
                    "id": user_auth.id,
                    "username": user_auth.username,
                    "twitter_user_id": user_auth.twitter_user_id
                }
            }
        else:
            raise HTTPException(status_code=400, detail="Failed to get access token from Twitter")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Access token error: {str(e)}")

# Tweet Management Routes
@api_router.get("/tweets", response_model=List[Tweet])
async def get_tweets(limit: int = 50, source: Optional[str] = None):
    """Get stored tweets"""
    query = {}
    if source:
        query["source"] = source
    
    tweets = await db.tweets.find(query).limit(limit).sort("created_at", -1).to_list(length=None)
    return [Tweet(**tweet) for tweet in tweets]

@api_router.post("/tweets/extract")
async def extract_tweets(topic: str, count: int = 20):
    """Extract tweets from Twitter (simulated for now)"""
    try:
        # For demo purposes, we'll simulate tweet extraction
        # In real implementation, this would use Twitter API v2 search endpoints
        
        simulated_tweets = []
        for i in range(min(count, 10)):  # Limit to 10 for demo
            tweet_text = f"This is a sample tweet about {topic} #{i+1}. Great insights and valuable content!"
            filtered_text, is_filtered = filter_abusive_content(tweet_text)
            
            tweet = Tweet(
                tweet_id=f"sim_{uuid.uuid4()}",
                text=filtered_text,
                author=f"user_{i+1}",
                source="extracted",
                is_filtered=is_filtered
            )
            
            # Store in database
            await db.tweets.insert_one(tweet.dict())
            simulated_tweets.append(tweet)
        
        return {
            "success": True,
            "extracted_count": len(simulated_tweets),
            "tweets": simulated_tweets
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Tweet extraction error: {str(e)}")

@api_router.post("/tweets/generate")
async def generate_tweets(request: TweetGenerationRequest):
    """Generate new tweets using LLM"""
    try:
        # Get recent tweets on the topic for context
        recent_tweets = await db.tweets.find({"source": "extracted"}).limit(10).to_list(length=None)
        source_tweet_texts = [tweet["text"] for tweet in recent_tweets]
        
        generated_tweets = []
        
        for _ in range(request.count):
            # Generate tweet
            generated_text, is_filtered = await generate_tweet_with_llm(
                request.topic, 
                request.style, 
                source_tweet_texts
            )
            
            # Create generated tweet record
            generated_tweet = GeneratedTweet(
                original_tweets=source_tweet_texts[:3],  # Store first 3 as reference
                generated_text=generated_text,
                style=request.style,
                is_approved=not is_filtered  # Auto-approve if not filtered
            )
            
            # Store in database
            await db.generated_tweets.insert_one(generated_tweet.dict())
            generated_tweets.append(generated_tweet)
        
        return {
            "success": True,
            "generated_count": len(generated_tweets),
            "tweets": generated_tweets
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Tweet generation error: {str(e)}")

@api_router.get("/tweets/generated", response_model=List[GeneratedTweet])
async def get_generated_tweets(limit: int = 20):
    """Get generated tweets"""
    tweets = await db.generated_tweets.find().limit(limit).sort("created_at", -1).to_list(length=None)
    return [GeneratedTweet(**tweet) for tweet in tweets]

@api_router.post("/tweets/{tweet_id}/approve")
async def approve_tweet(tweet_id: str):
    """Approve a generated tweet for posting"""
    result = await db.generated_tweets.update_one(
        {"id": tweet_id},
        {"$set": {"is_approved": True}}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Tweet not found")
    
    return {"success": True, "message": "Tweet approved"}

@api_router.post("/tweets/{tweet_id}/post")
async def post_tweet_to_twitter(tweet_id: str, user_id: str):
    """Post approved tweet to Twitter"""
    try:
        # Get the tweet
        tweet = await db.generated_tweets.find_one({"id": tweet_id})
        if not tweet:
            raise HTTPException(status_code=404, detail="Tweet not found")
        
        if not tweet.get("is_approved", False):
            raise HTTPException(status_code=400, detail="Tweet not approved for posting")
        
        # Get user authentication
        user_auth = await db.user_auth.find_one({"id": user_id, "is_authenticated": True})
        if not user_auth:
            raise HTTPException(status_code=401, detail="User not authenticated with Twitter")
        
        # Post to Twitter (simulated for now)
        # In real implementation, use Twitter API v2 POST /2/tweets
        
        # Update tweet as posted
        await db.generated_tweets.update_one(
            {"id": tweet_id},
            {"$set": {"posted": True}}
        )
        
        return {
            "success": True,
            "message": "Tweet posted successfully",
            "tweet_url": f"https://twitter.com/{user_auth['username']}/status/simulated_tweet_id"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Tweet posting error: {str(e)}")

@api_router.get("/analytics", response_model=AnalyticsData)
async def get_analytics():
    """Get analytics data"""
    try:
        # Count tweets by type
        total_extracted = await db.tweets.count_documents({"source": "extracted"})
        total_generated = await db.generated_tweets.count_documents({})
        total_posted = await db.generated_tweets.count_documents({"posted": True})
        
        # Get trending topics (simulated)
        trending_topics = ["AI", "Technology", "Innovation", "Social Media", "Digital Marketing"]
        
        # Sentiment distribution (simulated)
        sentiment_distribution = {
            "positive": 45,
            "neutral": 35,
            "negative": 20
        }
        
        return AnalyticsData(
            total_tweets_extracted=total_extracted,
            total_tweets_generated=total_generated,
            total_tweets_posted=total_posted,
            trending_topics=trending_topics,
            sentiment_distribution=sentiment_distribution
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analytics error: {str(e)}")

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()