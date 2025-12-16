"""
Test script for AgentCore + LiveKit + Nova Sonic integration
"""
import os
import asyncio
from livekit import api
from dotenv import load_dotenv
from nova_realtime_agentcore import invoke

load_dotenv()

class MockContext:
    """Mock context for local testing"""
    def __init__(self, session_id="test-session-123"):
        self.session_id = session_id

async def test_livekit_agent():
    """Test LiveKit agent with Nova Sonic"""
    
    # Get LiveKit credentials from environment
    livekit_url = os.getenv("LIVEKIT_URL")
    livekit_api_key = os.getenv("LIVEKIT_API_KEY")
    livekit_api_secret = os.getenv("LIVEKIT_API_SECRET")
    
    if not all([livekit_url, livekit_api_key, livekit_api_secret]):
        print("Error: Missing LiveKit credentials in .env file")
        return
    
    # Generate room name
    room_name = "test-interview-room"
    
    # Generate access token for agent
    token = api.AccessToken(livekit_api_key, livekit_api_secret)
    token.with_identity("interview-agent")
    token.with_name("Lexis Interview Agent")
    token.with_grants(api.VideoGrants(
        room_join=True,
        room=room_name,
        can_publish=True,
        can_subscribe=True,
    ))
    agent_token = token.to_jwt()
    
    print("=" * 60)
    print("LIVEKIT + NOVA SONIC AGENT TEST")
    print("=" * 60)
    print(f"Room: {room_name}")
    print(f"LiveKit URL: {livekit_url}")
    print(f"Agent Token: {agent_token[:50]}...")
    print("=" * 60)
    
    # Create payload with room credentials
    payload = {
        "room_url": livekit_url,
        "room_token": agent_token
    }
    
    context = MockContext()
    
    print("\nInvoking agent...")
    result = await invoke(payload, context)
    
    print("\nResult:")
    print(result)

if __name__ == "__main__":
    asyncio.run(test_livekit_agent())
