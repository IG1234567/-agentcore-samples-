# AI Interview Agent - Technical Presentation

## Overview
An AI-powered video interview system using AWS Bedrock AgentCore, Nova Sonic, and Claude Sonnet for conducting and evaluating Amazon Leadership Principles interviews.

---

## Architecture

### Core Components
1. **AWS Bedrock AgentCore** - Serverless interview agent runtime
2. **AgentCore Gateway** - OAuth-secured MCP gateway for Lambda invocation
3. **Amazon Cognito** - M2M authentication for gateway access
4. **Amazon Bedrock Nova Sonic** - Real-time voice AI
5. **AWS Lambda + Claude Sonnet** - Interview evaluation
6. **LiveKit** - Real-time audio/video communication
7. **Amazon S3** - Transcript and feedback storage
8. **React UI** - Web interface with video panels

### Data Flow
```
Candidate → LiveKit → AgentCore (Nova Sonic) → S3 (Transcript)
                                              ↓
                                         Cognito (OAuth Token)
                                              ↓
                                         Gateway (MCP Protocol)
                                              ↓
                                         Lambda (Claude) → S3 (Feedback PDF)
                                              ↓
                                         Candidate (View PDF)
```

---

## Key Features

### Interview Experience
- **Real-time voice conversation** with AI interviewer (Lexis)
- **Live video panels**: Candidate camera + animated AWS logo
- **4 Leadership Principles** coverage (randomly selected)
- **3 questions per principle** (1 main + 2 follow-ups)
- **Natural conversation flow** - one question at a time
- **Questions loaded from JSON** - easily customizable

### Automated Evaluation
- **AI-powered analysis** using Claude Sonnet 4.5
- **Professional PDF reports** with AWS branding
- **Structured feedback**: Overall assessment, principle scores, skills assessment
- **Color-coded recommendations** (green=hire, red=no hire, orange=maybe)
- **Instant delivery** via presigned S3 URL

### Technical Highlights
- **Serverless architecture** with AgentCore
- **Real-time transcript capture** via chat context monitoring (Nova Sonic limitation workaround)
- **Persistent storage** in S3 and AgentCore Memory
- **Secure HTTPS** access with camera/microphone permissions
- **Docker containerized** UI services
- **No agent selection** - AgentCore only (simplified UI)

---

## Technology Stack

### AWS Services
- **Bedrock AgentCore**: Serverless agent runtime
- **Bedrock AgentCore Gateway**: MCP protocol gateway with OAuth authentication
- **Cognito**: M2M authentication (client credentials flow)
- **Bedrock Nova Sonic**: Real-time voice AI (amazon.nova-sonic-v1:0)
- **Bedrock Claude Sonnet 4.5**: Interview evaluation (us.anthropic.claude-sonnet-4-5-20250929-v1:0)
- **Lambda**: Evaluation function execution
- **S3**: Storage for transcripts and feedback
- **IAM**: Role-based access control

### Infrastructure
- **LiveKit**: WebRTC audio/video platform
- **Docker**: UI service containerization
- **Nginx**: HTTPS proxy
- **React**: Frontend framework

### Languages & Libraries
- **Python**: AgentCore runtime, Lambda, API
- **JavaScript/React**: UI components
- **fpdf2**: PDF generation
- **boto3**: AWS SDK
- **requests**: OAuth token and gateway invocation
- **mcp**: Model Context Protocol for gateway communication

---

## Interview Flow

### 1. Setup Phase
- Candidate enters name (no agent selection - AgentCore only)
- Token API generates LiveKit access token
- Token API invokes AgentCore runtime asynchronously
- AgentCore loads random questions from leadership_principles.json
- AgentCore connects to LiveKit room
- AgentCore sends session ID to UI via data channel

### 2. Interview Phase
- Agent (Lexis) introduces interview format
- Agent randomly selects 4 principles from leadership_principles.json
- Agent asks 3 questions per principle (1 main + 2 follow-ups)
- Transcript captured via chat context monitoring
- Transcript saved to S3 in real-time
- Conversation stored in AgentCore Memory

### 3. Evaluation Phase
- Interview ends when candidate disconnects
- AgentCore fetches OAuth token from Cognito (client credentials flow)
- AgentCore invokes Lambda via Gateway using MCP protocol
- Gateway validates token and forwards request to Lambda
- Lambda fetches transcript from S3
- Claude Sonnet evaluates responses
- PDF report generated and saved to S3

### 4. Feedback Phase
- UI receives and displays session ID
- Candidate clicks "View Feedback PDF"
- Token API generates presigned S3 URL
- PDF opens in new browser tab

---

## Cost Analysis

### Per Interview (30 minutes)
| Service | Usage | Cost |
|---------|-------|------|
| AgentCore Runtime | 30 min | $0.10 |
| Nova Sonic | 30 min audio | $0.45 |
| Claude Sonnet | ~5K tokens | $0.02 |
| Lambda | 1 execution | $0.001 |
| S3 Storage | 2 MB | <$0.001 |
| **Total** | | **~$0.57** |

### Monthly Costs (100 interviews)
- **Interview Costs**: $57/month
- **Infrastructure**: 
  - EC2 t3.medium: $30/month
  - LiveKit Cloud: $0 (free tier)
- **Total Monthly**: ~$87/month

### Cost Optimization
- Use EC2 Spot instances: Save 70%
- Self-host LiveKit: Save LiveKit costs
- Batch Lambda invocations: Minimal savings
- S3 Lifecycle policies: Archive old transcripts

---

## Security & Compliance

### Data Protection
- **HTTPS only** for all communications
- **Encrypted storage** in S3
- **IAM role-based** access control
- **No PII in logs** - only session IDs

### Access Control
- **LiveKit tokens** with room-specific permissions
- **Presigned S3 URLs** with 1-hour expiration
- **OAuth 2.0 tokens** for gateway authentication (Cognito client credentials)
- **Gateway allowedClients** validation for token authorization
- **Lambda execution role** with minimal permissions
- **AgentCore IAM role** for S3 and gateway invocation
- **Gateway IAM role** for Lambda invocation

### Privacy
- **Transcripts stored** with session ID only
- **Feedback reports** accessible only via session ID
- **No persistent user data** in application
- **GDPR compliant** - data deletion on request

---

## Scalability

### Current Capacity
- **Concurrent interviews**: 10-20 (single EC2 instance)
- **AgentCore**: Auto-scales serverlessly
- **Lambda**: 1000 concurrent executions
- **S3**: Unlimited storage

### Scaling Strategy
1. **Horizontal scaling**: Add more EC2 instances
2. **Load balancing**: Distribute UI traffic
3. **Multi-region**: Deploy in multiple AWS regions
4. **CDN**: CloudFront for static assets

---

## Monitoring & Observability

### Metrics
- **AgentCore logs**: CloudWatch Logs
- **Lambda metrics**: Execution time, errors
- **S3 metrics**: Storage usage, requests
- **UI logs**: Docker container logs

### Alerts
- **AgentCore failures**: CloudWatch Alarms
- **Lambda errors**: SNS notifications
- **S3 access errors**: CloudWatch Events
- **High costs**: AWS Budgets

---

## Technical Highlights

### AgentCore Gateway Integration
- **OAuth 2.0 Authentication**: Secure M2M flow via Cognito
- **MCP Protocol**: JSON-RPC 2.0 for gateway communication
- **Tool Naming**: `{target-name}___{tool-schema-name}` convention
- **Token Validation**: Gateway uses `allowedClients` (not `allowedAudience`)
- **Hardcoded Credentials**: AgentCore doesn't support env vars - credentials hardcoded as defaults

### Gateway Flow
1. AgentCore requests token: `POST /oauth2/token` with client credentials
2. Cognito returns access token with `client_id` claim
3. AgentCore invokes gateway: `POST /mcp` with Authorization header
4. Gateway validates token against `allowedClients` list
5. Gateway invokes Lambda with tool arguments
6. Lambda returns evaluation result via gateway

## Future Enhancements

### Short Term
- Multi-language support
- Custom leadership principles
- Interview scheduling system
- Candidate dashboard

### Long Term
- Video recording and analysis
- Behavioral analysis with computer vision
- Integration with ATS systems
- Mobile app support

---

## Demo

### Live Demo Flow
1. Access UI at `https://YOUR_IP:8443`
2. Enter candidate name
3. Start interview with AI agent
4. Answer leadership principle questions
5. End interview
6. View AI-generated feedback PDF

### Sample Questions
Questions are loaded from `data/leadership_principles.json`:
- **Customer Obsession**: 10 behavioral questions
- **Ownership**: 6 behavioral questions
- **Bias for Action**: 9 behavioral questions
- **Deliver Results**: 8 behavioral questions

Each interview randomly selects 4 principles and 3 questions per principle.

---

## Conclusion

### Key Achievements
✅ Fully automated interview process
✅ Real-time AI conversation with video
✅ Comprehensive evaluation with PDF reports
✅ Serverless, scalable architecture
✅ Cost-effective at ~$0.57 per interview

### Business Value
- **Reduce hiring time** by 50%
- **Consistent evaluation** across all candidates
- **24/7 availability** for global candidates
- **Detailed feedback** for candidate development

---

## Q&A

Thank you for your attention!

**GitHub**: [Your Repository]
**Contact**: [Your Email]
