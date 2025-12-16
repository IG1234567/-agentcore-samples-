"""
Local test script for Interview AgentCore
"""
import json
from nova_realtime_agentcore import invoke

class MockContext:
    """Mock context for local testing"""
    def __init__(self, session_id="test-session-123"):
        self.session_id = session_id

def test_interview():
    """Test interview flow locally"""
    
    print("=" * 60)
    print("INTERVIEW AGENT - LOCAL TEST")
    print("=" * 60)
    
    context = MockContext()
    
    # Test 1: Initial greeting
    print("\n[TEST 1] Initial greeting")
    payload = {"prompt": "Hello"}
    result = invoke(payload, context)
    print(f"Agent: {result['response']}")
    
    # Test 2: Candidate introduction
    print("\n[TEST 2] Candidate introduction")
    payload = {"prompt": "My name is John Doe, I'm a software engineer with 5 years of experience in cloud computing."}
    result = invoke(payload, context)
    print(f"Agent: {result['response']}")
    
    # Test 3: Answer to first question
    print("\n[TEST 3] Answer to leadership principle question")
    payload = {"prompt": "I always prioritize customer feedback in my development process. For example, I implemented a feature request system that reduced customer complaints by 40%."}
    result = invoke(payload, context)
    print(f"Agent: {result['response']}")
    
    # Test 4: Interactive mode
    print("\n" + "=" * 60)
    print("INTERACTIVE MODE - Type your responses (or 'quit' to exit)")
    print("=" * 60)
    
    while True:
        user_input = input("\nYou: ").strip()
        if user_input.lower() in ['quit', 'exit', 'q']:
            break
        
        if not user_input:
            continue
            
        payload = {"prompt": user_input}
        result = invoke(payload, context)
        print(f"\nAgent: {result['response']}")
        
        # Check for interview end
        if "[END_INTERVIEW]" in result['response']:
            print("\n" + "=" * 60)
            print("INTERVIEW COMPLETED")
            print("=" * 60)
            break

if __name__ == "__main__":
    test_interview()
