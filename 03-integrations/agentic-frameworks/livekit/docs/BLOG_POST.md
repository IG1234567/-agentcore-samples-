# Build an AI-Powered Interview Agent with Amazon Bedrock Nova Sonic, AgentCore, and LiveKit

## Introduction

Conducting technical interviews at scale is a significant challenge for organizations. Traditional interview processes are time-consuming, require significant human resources, and can introduce inconsistencies in candidate evaluation. What if you could automate the initial screening process with an AI agent that conducts natural, voice-based interviews while maintaining consistency and providing detailed feedback?

In this post, we'll show you how to build an end-to-end AI interview system using Amazon Bedrock Nova Sonic for real-time voice conversations, AWS Bedrock AgentCore for serverless agent orchestration, and LiveKit for audio/video communication. The system conducts behavioral interviews based on Amazon Leadership Principles, automatically evaluates responses using Claude Sonnet, and generates comprehensive PDF feedback reports.

## Solution Overview

Our AI interview agent, named "Lexis," conducts 30-minute behavioral interviews covering four randomly selected Amazon Leadership Principles. The system handles the complete interview lifecycle:

1. **Real-time voice conversation** with natural turn-taking and follow-up questions
2. **Automatic transcript capture** and storage in Amazon S3
3. **AI-powered evaluation** using Claude Sonnet 4.5
4. **PDF feedback generation** with detailed assessments and recommendations

### Architecture

The solution leverages several AWS services and open-source technologies:

- **Amazon Bedrock Nova Sonic**: Provides real-time voice AI capabilities with natural speech synthesis and conversation handling
- **AWS Bedrock AgentCore**: Serverless runtime for deploying and scaling the interview agent
- **AgentCore Gateway**: OAuth-secured MCP (Model Context Protocol) gateway for secure Lambda invocation
- **Amazon Cognito**: Machine-to-machine authentication for gateway access
- **AWS Lambda**: Executes interview evaluation logic using Claude Sonnet
- **Amazon S3**: Stores interview transcripts and feedback reports
- **LiveKit**: Manages real-time audio/video communication between candidates and the AI agent
- **React**: Powers the web-based interview interface

![Architecture Diagram](architecture-diagram.png)

### Data Flow

1. Candidate enters their name and joins the interview room
2. AgentCore runtime connects to LiveKit and initiates Nova Sonic session
3. AI agent conducts the interview with voice-based questions and responses
4. Transcript is captured in real-time and saved to S3
5. Upon interview completion, AgentCore fetches OAuth token from Cognito
6. AgentCore invokes Lambda via Gateway using MCP protocol
7. Lambda evaluates the transcript using Claude Sonnet 4.5
8. PDF feedback report is generated and saved to S3
9. Candidate receives a presigned URL to view their feedback

## Key Features

### Natural Voice Conversations

Nova Sonic provides human-like voice interactions with:
- Natural speech synthesis with appropriate pacing and intonation
- Real-time audio processing with low latency (<300ms)
- Automatic turn-taking without awkward pauses
- Context-aware follow-up questions

### Intelligent Interview Flow

The agent follows a structured interview process:
- Introduces itself and explains the interview format
- Randomly selects 4 leadership principles from a configurable set
- Asks 3 questions per principle (1 main + 2 follow-ups)
- Adapts follow-up questions based on candidate responses
- Maintains conversation context throughout the session

### Automated Evaluation

Claude Sonnet 4.5 analyzes interview transcripts to provide:
- Overall performance assessment
- Individual scores for each leadership principle
- Skills assessment (communication, problem-solving, leadership)
- Specific strengths and areas for improvement
- Hiring recommendation (hire, no hire, maybe)

### Professional Feedback Reports

Generated PDF reports include:
- AWS branding and professional formatting
- Color-coded recommendations
- Detailed principle-by-principle analysis
- Actionable feedback for candidate development

## Implementation Details

### Setting Up Nova Sonic with AgentCore

The core of our solution is the AgentCore runtime that orchestrates the interview using Nova Sonic. Here's how we initialize the agent:

```python
from bedrock_agentcore import BedrockAgentCoreApp
from livekit.agents import AgentSession, Agent
from livekit.plugins import aws

app = BedrockAgentCoreApp()

@app.entrypoint
async def invoke(payload, context):
    # Connect to LiveKit room
    room = rtc.Room()
    await room.connect(room_url, room_token)
    
    # Create Nova Sonic session
    session = AgentSession(
        llm=aws.realtime.RealtimeModel(
            tool_choice="auto",
            max_tokens=10000,
        )
    )
    
    # Create agent with interview instructions
    agent = Agent(
        instructions=interview_instructions,
        chat_ctx=chat_context
    )
    
    # Start the session
    await session.start(
        room=room,
        agent=agent,
        room_output_options=RoomOutputOptions(
            audio_enabled=True,
            audio_sample_rate=24000,
            transcription_enabled=True,
        ),
    )
```

### Configuring Interview Questions

Leadership principles and questions are loaded from a JSON configuration file, making it easy to customize the interview content:

```python
def load_interview_questions():
    with open('leadership_principles.json', 'r') as f:
        all_principles = json.load(f)
    
    # Randomly select 4 principles
    selected_principles = random.sample(all_principles, 4)
    
    # Pick 3 questions per principle
    for principle in selected_principles:
        questions = random.sample(
            principle['questions'], 
            min(3, len(principle['questions']))
        )
```

### Implementing OAuth-Secured Gateway Integration

To securely invoke Lambda for evaluation, we use AgentCore Gateway with Cognito authentication:

```python
def fetch_gateway_token():
    """Fetch OAuth access token from Cognito"""
    response = requests.post(
        token_url,
        data=f"grant_type=client_credentials&client_id={client_id}&client_secret={client_secret}&scope={scope}",
        headers={'Content-Type': 'application/x-www-form-urlencoded'}
    )
    return response.json().get('access_token')

def invoke_gateway_tool(tool_name, arguments):
    """Invoke Lambda via Gateway using MCP protocol"""
    access_token = fetch_gateway_token()
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {access_token}"
    }
    
    payload = {
        "jsonrpc": "2.0",
        "id": "invoke-tool-request",
        "method": "tools/call",
        "params": {
            "name": tool_name,
            "arguments": arguments
        }
    }
    
    response = requests.post(gateway_url, headers=headers, json=payload)
    return response.json()
```

### Evaluating Interviews with Claude Sonnet

The Lambda function uses Claude Sonnet 4.5 to analyze interview transcripts:

```python
def lambda_handler(event, context):
    # Fetch transcript from S3
    transcript = s3.get_object(
        Bucket=bucket_name,
        Key=f"transcripts/{session_id}.json"
    )
    
    # Prepare evaluation prompt
    prompt = f"""Analyze this interview transcript and provide:
    1. Overall assessment
    2. Scores for each leadership principle (1-5)
    3. Skills assessment
    4. Specific strengths and improvements
    5. Hiring recommendation
    
    Transcript: {transcript}"""
    
    # Invoke Claude Sonnet
    response = bedrock.invoke_model(
        modelId="us.anthropic.claude-sonnet-4-5-20250929-v1:0",
        body=json.dumps({
            "anthropic_version": "bedrock-2023-05-31",
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 4096
        })
    )
    
    # Generate PDF report
    pdf = generate_pdf_report(evaluation)
    
    # Save to S3
    s3.put_object(
        Bucket=bucket_name,
        Key=f"feedback/{session_id}/feedback.pdf",
        Body=pdf
    )
```

### Building the React Interview Interface

The frontend provides a clean, professional interface with video panels:

```javascript
function InterviewUI() {
  const [room, setRoom] = useState(null);
  const [sessionId, setSessionId] = useState(null);

  const joinInterview = async (candidateName) => {
    // Get LiveKit token
    const response = await fetch('/api/token', {
      method: 'POST',
      body: JSON.stringify({ identity: candidateName })
    });
    const { token, room_url } = await response.json();
    
    // Connect to LiveKit room
    const liveKitRoom = new Room();
    await liveKitRoom.connect(room_url, token);
    setRoom(liveKitRoom);
    
    // Start AgentCore runtime
    await fetch('/api/start-agent', {
      method: 'POST',
      body: JSON.stringify({ room_url, token })
    });
  };

  return (
    <div className="interview-container">
      <div className="video-panel">
        <VideoTrack participant={localParticipant} />
      </div>
      <div className="agent-panel">
        <AWSLogo animated />
      </div>
    </div>
  );
}
```

## Deployment Guide

### Prerequisites

- AWS Account with Bedrock access (Nova Sonic and Claude Sonnet models)
- LiveKit account and credentials
- Docker and Docker Compose installed
- EC2 instance (t3.medium or larger recommended)

### Step 1: Deploy Lambda Function

```bash
cd src/lambda

# Create Lambda layer for PDF generation
aws lambda publish-layer-version --layer-name fpdf2-layer \
  --zip-file fileb://fpdf-layer.zip --compatible-runtimes python3.11

# Deploy Lambda function
zip function.zip evaluate_interview.py
aws lambda create-function --function-name EvaluateInterview \
  --runtime python3.11 --handler evaluate_interview.lambda_handler \
  --zip-file fileb://function.zip --role <LAMBDA_ROLE_ARN> \
  --layers <LAYER_ARN> --timeout 60 --memory-size 512
```

### Step 2: Setup Cognito and AgentCore Gateway

```bash
cd src/gateway
python setup_gateway.py
# Creates:
# - Cognito User Pool
# - Resource Server with scope 'invoke'
# - M2M Client with client credentials flow
# - AgentCore Gateway with Lambda target
```

### Step 3: Configure Gateway Credentials

Create `src/agentcore/config/gateway_config.json`:

```json
{
  "gateway_url": "https://YOUR-GATEWAY-ID.gateway.bedrock-agentcore.REGION.amazonaws.com/mcp",
  "client_id": "YOUR_COGNITO_CLIENT_ID",
  "client_secret": "YOUR_COGNITO_CLIENT_SECRET",
  "token_url": "https://YOUR-USER-POOL.auth.REGION.amazoncognito.com/oauth2/token",
  "scope": "interview-gateway/invoke"
}
```

### Step 4: Deploy AgentCore Runtime

```bash
cd src/agentcore

# Configure AgentCore CLI
agentcore configure

# Deploy the agent
agentcore launch
```

### Step 5: Start UI Services

```bash
# Configure environment variables
cp .env.example .env
# Edit .env with your credentials

# Generate SSL certificates
mkdir -p ssl
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout ssl/nginx.key -out ssl/nginx.crt \
  -subj "/CN=localhost"

# Start Docker containers
docker-compose -f docker-compose.ui.yml up -d --build
```

### Step 6: Access the Interview System

Navigate to `https://YOUR_PUBLIC_IP:8443` in your browser.

## Cost Analysis

The solution is cost-effective for organizations conducting regular interviews:

**Per 30-minute interview:**
- AgentCore Runtime: ~$0.10
- Nova Sonic (30 min audio): ~$0.45
- Claude Sonnet Evaluation: ~$0.02
- Lambda Execution: ~$0.001
- S3 Storage: <$0.001
- **Total: ~$0.57 per interview**

**Monthly costs (100 interviews):**
- Interview costs: $57/month
- EC2 t3.medium: $30/month
- LiveKit Cloud: $0 (free tier)
- **Total: ~$87/month**

For comparison, a human recruiter conducting 100 interviews would cost significantly more in time and resources.

## Best Practices and Considerations

### Security

1. **Use HTTPS**: Required for browser microphone/camera access
2. **Implement IAM roles**: Follow least-privilege principle for all AWS services
3. **Rotate credentials**: Use AWS Secrets Manager for sensitive configuration
4. **Validate tokens**: Gateway uses `allowedClients` for OAuth token validation

### Scalability

1. **Serverless architecture**: AgentCore auto-scales based on demand
2. **Concurrent interviews**: Support 10-20 concurrent interviews per EC2 instance
3. **Multi-region deployment**: Deploy in multiple regions for global availability
4. **CDN integration**: Use CloudFront for static assets

### Monitoring

1. **CloudWatch Logs**: Monitor AgentCore and Lambda execution
2. **Custom metrics**: Track interview completion rates and evaluation scores
3. **Alerts**: Set up SNS notifications for failures
4. **Cost tracking**: Use AWS Budgets to monitor spending

### Customization

1. **Interview questions**: Easily modify `leadership_principles.json`
2. **Evaluation criteria**: Adjust Claude Sonnet prompts for different roles
3. **Agent personality**: Customize Nova Sonic instructions
4. **UI branding**: Update React components with your company branding

## Limitations and Workarounds

### Nova Sonic Transcription

Nova Sonic's Realtime API doesn't expose transcription events directly. We work around this by monitoring the chat context:

```python
# Capture transcript via chat context monitoring
chat_history = ChatHistory()
while session.is_active():
    current_context = agent.chat_ctx.messages
    chat_history.update(current_context)
    await asyncio.sleep(1)
```

### AgentCore Environment Variables

AgentCore doesn't support environment variables via YAML configuration. We externalize credentials using JSON config files:

```python
def load_gateway_config():
    config_paths = ["/app/config/gateway_config.json"]
    for path in config_paths:
        if os.path.exists(path):
            with open(path, 'r') as f:
                return json.load(f)
```

## Conclusion

This AI interview agent demonstrates the power of combining Amazon Bedrock Nova Sonic's real-time voice capabilities with AgentCore's serverless orchestration and Claude Sonnet's advanced reasoning. The solution provides:

- **Consistency**: Every candidate receives the same structured interview experience
- **Scalability**: Conduct unlimited interviews without human bottlenecks
- **Cost-effectiveness**: ~$0.57 per interview vs. hours of recruiter time
- **Quality**: Detailed AI-powered evaluations with actionable feedback

Organizations can use this as a foundation for building custom interview agents tailored to their specific needs, whether for technical screening, customer service roles, or leadership assessments.

## Next Steps

To get started with your own AI interview agent:

1. Clone the repository: [GitHub Link]
2. Follow the deployment guide in the README
3. Customize interview questions for your use case
4. Deploy to your AWS account
5. Start conducting AI-powered interviews!

## Additional Resources

- [Amazon Bedrock Nova Sonic Documentation](https://docs.aws.amazon.com/bedrock/latest/userguide/nova-sonic.html)
- [AWS Bedrock AgentCore Documentation](https://docs.aws.amazon.com/bedrock/latest/userguide/agentcore.html)
- [LiveKit Documentation](https://docs.livekit.io/)
- [Model Context Protocol (MCP) Specification](https://modelcontextprotocol.io/)

---

**About the Author**

[Your bio and contact information]

**Tags**: #AWS #MachineLearning #AI #Bedrock #NovaSonic #AgentCore #LiveKit #Interviews #Automation
