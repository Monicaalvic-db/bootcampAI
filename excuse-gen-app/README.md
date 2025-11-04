# Excuse Email Draft Tool

A complete web application that generates creative excuse emails using AI, built with FastAPI backend and React frontend. Works seamlessly both locally and deployed to Databricks Apps.

![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.83+-green.svg)
![React](https://img.shields.io/badge/React-18-blue.svg)

## Features

- 🎯 **Multiple Excuse Categories**: Running Late, Missed Meeting, Deadline, WFH/OOO, Social, Travel
- 🎭 **Tone Selection**: Sincere, Playful, Corporate
- 📊 **Seriousness Control**: Adjustable slider from very silly to very serious
- 🤖 **AI-Powered**: Uses Databricks Model Serving LLM for creative generation
- 🎨 **Modern UI**: Beautiful React + Tailwind CSS interface
- 📋 **Copy to Clipboard**: One-click copying of generated emails
- 🔄 **Real-time Generation**: Fast, responsive AI-powered email creation
- 📱 **Responsive Design**: Works on desktop and mobile devices
- 🚀 **Production Ready**: Comprehensive error handling and logging

## Project Structure

```
excuse-gen-app/
├── app.yaml                    # Databricks Apps configuration
├── requirements.txt            # Python dependencies
├── src/
│   └── app.py                 # FastAPI backend entry point
├── public/
│   └── index.html             # Single-page React + Tailwind CSS frontend
├── README.md                  # This file
└── .gitignore                 # Git ignore patterns
```

## Quick Start

### Prerequisites

- Python 3.8 or higher
- Databricks workspace with Model Serving enabled
- Databricks personal access token

### Local Development Setup

1. **Clone or navigate to the project directory**:
   ```bash
   cd excuse-gen-app
   ```

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**:
   Create a `.env` file in the project root:
   ```bash
   cat > .env << EOF
   DATABRICKS_API_TOKEN=your_databricks_personal_access_token
   DATABRICKS_ENDPOINT_URL=https://dbc-32cf6ae7-cf82.staging.cloud.databricks.com/serving-endpoints/databricks-gpt-oss-120b/invocations
   EOF
   ```

4. **Run the application**:
   ```bash
   python -m uvicorn src.app:app --host 0.0.0.0 --port 8000 --reload
   ```

5. **Open your browser**:
   Navigate to [http://localhost:8000](http://localhost:8000)

### Alternative: Run with Python directly

```bash
cd src
python app.py
```

## Usage

### Generating an Excuse Email

1. **Select Category**: Choose the type of excuse (Running Late, Missed Meeting, etc.)
2. **Choose Tone**: Pick your preferred tone (Sincere, Playful, Corporate)
3. **Adjust Seriousness**: Use the slider to set how serious/silly the excuse should be (1-5)
4. **Fill in Details**:
   - Recipient Name: Who you're sending the email to
   - Your Name: Your name for the sign-off
   - ETA/When: Time context (e.g., "15 minutes", "tomorrow")
5. **Click Generate**: Wait for the AI to craft your excuse
6. **Copy to Clipboard**: Click to copy the complete email (subject + body)

### Example Scenarios

**Running Late - Playful**
- Category: Running Late
- Tone: Playful
- Seriousness: 2 (Lighthearted)
- Result: Creative, fun excuse with personality

**Missed Meeting - Corporate**
- Category: Missed Meeting
- Tone: Corporate
- Seriousness: 5 (Very Serious)
- Result: Professional, formal apology

## Deployment to Databricks Apps

### Prerequisites

- Databricks CLI installed and configured
- Databricks workspace with Apps enabled
- Model Serving endpoint accessible

### Deployment Steps

1. **Configure Databricks CLI** (if not already done):
   ```bash
   databricks configure --host https://your-workspace.cloud.databricks.com
   ```

2. **Create App Secret**:
   In your Databricks workspace, create an App secret with:
   - Key: `databricks_token`
   - Value: Your Databricks personal access token

3. **Deploy the application**:
   ```bash
   databricks apps deploy excuse-gen-app --source-code-path ./excuse-gen-app
   ```

4. **Verify deployment**:
   ```bash
   databricks apps list
   databricks apps get excuse-gen-app
   ```

5. **Access your app**:
   Navigate to the URL provided by Databricks Apps (typically shown in the CLI output)

### Databricks Apps Configuration

The `app.yaml` file configures the deployment:

```yaml
command: [
  "uvicorn",
  "src.app:app",
  "--host", "0.0.0.0",
  "--port", "8000"
]

env:
  - name: 'DATABRICKS_API_TOKEN'
    valueFrom: databricks_token  # References App secret
  - name: 'DATABRICKS_ENDPOINT_URL'
    value: "https://dbc-32cf6ae7-cf82.staging.cloud.databricks.com/serving-endpoints/databricks-gpt-oss-120b/invocations"
```

**Important Notes**:
- Port must be 8000 (Databricks Apps requirement)
- Secrets use `valueFrom` to reference App secrets
- Command format is an array, not a string

## API Documentation

### Endpoints

#### Generate Excuse
```http
POST /api/generate-excuse
Content-Type: application/json

{
  "category": "Running Late",
  "tone": "Playful",
  "seriousness": 3,
  "recipient_name": "Alex",
  "sender_name": "Mona",
  "eta_when": "15 minutes"
}
```

**Response**:
```json
{
  "subject": "Running Late - ETA 15 minutes",
  "body": "Dear Alex,\n\nI wanted to let you know...\n\nBest regards,\nMona",
  "success": true,
  "error": null
}
```

#### Health Check
```http
GET /health
GET /healthz
GET /ready
GET /ping
```

**Response**:
```json
{
  "status": "healthy",
  "service": "excuse-email-draft-tool",
  "version": "1.0.0",
  "timestamp": 1699123456.789
}
```

#### Metrics (Prometheus Format)
```http
GET /metrics
```

#### Debug Information
```http
GET /debug
```

**Response**:
```json
{
  "endpoint_url": "https://...",
  "token_configured": true,
  "host": "0.0.0.0",
  "port": 8000
}
```

## Technical Architecture

### Backend (FastAPI)

**Key Features**:
- CORS middleware for cross-origin requests
- Request/response logging for debugging
- Comprehensive error handling
- Environment-based configuration
- Async HTTP client for LLM calls
- Multiple response format parsing
- Health check endpoints

**LLM Integration**:
- Structured prompt engineering
- Context-aware generation
- JSON response parsing with fallbacks
- Support for OpenAI and Databricks response formats

### Frontend (React + Tailwind CSS)

**Key Features**:
- Single-file application (no build process)
- CDN-based dependencies (React, Tailwind)
- Controlled form components
- Real-time validation
- Loading states and error handling
- Responsive two-column layout
- Clipboard API integration
- Smooth animations and transitions

**State Management**:
- React hooks for form state
- Async API calls with fetch
- Error boundary handling
- Success feedback

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `DATABRICKS_API_TOKEN` | Yes | - | Databricks personal access token |
| `DATABRICKS_ENDPOINT_URL` | Yes | - | Model Serving endpoint URL |
| `PORT` | No | 8000 | Server port (must be 8000 for Databricks Apps) |
| `HOST` | No | 0.0.0.0 | Server host binding |

## Troubleshooting

### Local Development Issues

**Error: DATABRICKS_API_TOKEN not configured**
- Solution: Create `.env` file with your token

**Error: Failed to connect to LLM service**
- Solution: Check endpoint URL and network connectivity
- Verify your token has access to Model Serving

**Error: Frontend not found**
- Solution: Ensure `public/index.html` exists
- Check file paths in terminal output

### Databricks Apps Issues

**Deployment fails**
- Verify Apps are enabled in your workspace
- Check that all files are under 10MB
- Ensure `app.yaml` syntax is correct

**App starts but doesn't work**
- Check logs: `databricks apps logs excuse-gen-app`
- Verify secret `databricks_token` exists
- Test health endpoint: `GET /health`

**LLM calls fail**
- Verify Model Serving endpoint is accessible from Apps
- Check token permissions
- Review logs for detailed error messages

## Performance Considerations

- **Response Time**: Typically 2-5 seconds for generation
- **Concurrent Users**: Scales with FastAPI async architecture
- **LLM Timeout**: 30 seconds configured
- **Frontend**: No build process = instant loads

## Security Best Practices

1. **Never commit `.env` files** - Use `.env.example` as template
2. **Use Databricks secrets** - Don't hardcode tokens in `app.yaml`
3. **Review generated content** - AI-generated emails should be reviewed
4. **HTTPS in production** - Databricks Apps provides this automatically
5. **Token rotation** - Regularly rotate your access tokens

## Development

### Adding New Features

**New excuse category**:
1. Add to `categories` array in `index.html`
2. No backend changes needed (LLM adapts)

**New tone**:
1. Add to `tones` array in `index.html`
2. Optionally adjust prompt in `app.py`

**Custom prompt engineering**:
1. Modify `build_excuse_prompt()` in `src/app.py`
2. Adjust temperature/max_tokens in `call_databricks_llm()`

### Testing

**Local testing**:
```bash
# Start server
python -m uvicorn src.app:app --host 0.0.0.0 --port 8000

# Test API directly
curl -X POST http://localhost:8000/api/generate-excuse \
  -H "Content-Type: application/json" \
  -d '{
    "category": "Running Late",
    "tone": "Playful",
    "seriousness": 3,
    "recipient_name": "Alex",
    "sender_name": "Mona",
    "eta_when": "15 minutes"
  }'

# Test health
curl http://localhost:8000/health
```

## Dependencies

### Python Backend
- `fastapi>=0.83.0` - Web framework
- `uvicorn>=0.16.0` - ASGI server
- `python-dotenv>=0.19.0` - Environment variable management
- `httpx>=0.22.0` - Async HTTP client
- `pydantic>=1.9.0` - Data validation

### Frontend (CDN)
- React 18 - UI framework
- React DOM 18 - DOM rendering
- Babel Standalone - JSX transformation
- Tailwind CSS - Utility-first CSS

## License

This project is provided as-is for educational and demonstration purposes.

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review Databricks Apps documentation
3. Check FastAPI documentation for backend issues
4. Review browser console for frontend errors

## Contributing

To contribute improvements:
1. Test locally first
2. Ensure Databricks Apps compatibility
3. Update documentation for any changes
4. Test deployment to Databricks Apps

## Acknowledgments

- Built with FastAPI and React
- Powered by Databricks Model Serving
- Styled with Tailwind CSS
- Deployed on Databricks Apps

---

**Built with ❤️ for the Databricks community**

