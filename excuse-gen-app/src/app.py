"""
Excuse Email Draft Tool - FastAPI Backend
Generates creative excuse emails using Databricks Model Serving LLM
"""

import os
import json
import logging
import time
from typing import Optional
from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# Load environment variables from .env file (for local development)
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Excuse Email Draft Tool",
    description="Generate creative excuse emails using AI",
    version="1.0.0"
)

# CORS middleware for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for local development and Databricks Apps
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request logging middleware for debugging
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all incoming requests for debugging Databricks Apps routing"""
    start_time = time.time()
    logger.info(f"Incoming request: {request.method} {request.url.path}")
    logger.info(f"Headers: {dict(request.headers)}")
    
    response = await call_next(request)
    
    duration = time.time() - start_time
    logger.info(f"Request completed: {request.method} {request.url.path} - Status: {response.status_code} - Duration: {duration:.2f}s")
    
    return response


# Environment configuration with fallback values
DATABRICKS_API_TOKEN = os.getenv("DATABRICKS_API_TOKEN", "")
DATABRICKS_ENDPOINT_URL = os.getenv(
    "DATABRICKS_ENDPOINT_URL",
    "https://dbc-32cf6ae7-cf82.staging.cloud.databricks.com/serving-endpoints/databricks-gpt-oss-120b/invocations"
)
PORT = int(os.getenv("PORT", "8000"))
HOST = os.getenv("HOST", "0.0.0.0")

logger.info(f"Configuration loaded - Endpoint: {DATABRICKS_ENDPOINT_URL}")
logger.info(f"Server will run on {HOST}:{PORT}")


# Request/Response Models
class ExcuseRequest(BaseModel):
    """Request model for excuse generation"""
    category: str = Field(..., description="Category of excuse")
    tone: str = Field(..., description="Tone of the email")
    seriousness: int = Field(..., ge=1, le=5, description="Seriousness level (1-5)")
    recipient_name: str = Field(..., description="Recipient's name")
    sender_name: str = Field(..., description="Sender's name")
    eta_when: str = Field(..., description="ETA or when information")


class ExcuseResponse(BaseModel):
    """Response model for generated excuse"""
    subject: str
    body: str
    success: bool = True
    error: Optional[str] = None


# Helper functions
def generate_fallback_excuse(request: ExcuseRequest) -> ExcuseResponse:
    """Generate a fallback excuse when LLM returns unexpected format"""
    
    category_templates = {
        "Running Late": {
            "subject": f"Running a bit behind - ETA {request.eta_when}",
            "body": f"Dear {request.recipient_name},\n\nI wanted to give you a heads up that I'm running about {request.eta_when} behind schedule. I apologize for the inconvenience and appreciate your patience.\n\nI'll be there as soon as possible.\n\nBest regards,\n{request.sender_name}"
        },
        "Missed Meeting": {
            "subject": f"Apologies for missing our meeting",
            "body": f"Dear {request.recipient_name},\n\nI sincerely apologize for missing our scheduled meeting. I would like to reschedule at your earliest convenience.\n\nPlease let me know what times work best for you.\n\nBest regards,\n{request.sender_name}"
        },
        "Deadline": {
            "subject": f"Update on deadline - Extension needed",
            "body": f"Dear {request.recipient_name},\n\nI'm writing to request an extension on the deadline. I'll need approximately {request.eta_when} to complete this properly.\n\nI appreciate your understanding and flexibility.\n\nBest regards,\n{request.sender_name}"
        },
        "WFH/OOO": {
            "subject": f"Working from home today",
            "body": f"Dear {request.recipient_name},\n\nI'll be working from home today. I'll be fully available and reachable throughout the day.\n\nPlease don't hesitate to reach out if you need anything.\n\nBest regards,\n{request.sender_name}"
        },
        "Social": {
            "subject": f"Can't make it tonight",
            "body": f"Hey {request.recipient_name},\n\nI'm so sorry but I won't be able to make it tonight. Something came up that I need to handle.\n\nLet's reschedule soon!\n\nBest,\n{request.sender_name}"
        },
        "Travel": {
            "subject": f"Travel delay - ETA {request.eta_when}",
            "body": f"Dear {request.recipient_name},\n\nI wanted to let you know about a travel delay. My new ETA is {request.eta_when}.\n\nI apologize for any inconvenience this may cause.\n\nBest regards,\n{request.sender_name}"
        }
    }
    
    template = category_templates.get(request.category, {
        "subject": f"{request.category} - {request.eta_when}",
        "body": f"Dear {request.recipient_name},\n\nI wanted to reach out regarding {request.category.lower()}. I'll be available {request.eta_when}.\n\nThank you for your understanding.\n\nBest regards,\n{request.sender_name}"
    })
    
    return ExcuseResponse(
        subject=template["subject"],
        body=template["body"],
        success=True
    )


def build_excuse_prompt(request: ExcuseRequest) -> str:
    """Build a structured prompt for the LLM"""
    
    seriousness_descriptions = {
        1: "very silly and absurd",
        2: "lighthearted and playful",
        3: "balanced with some humor",
        4: "professional and sincere",
        5: "very serious and formal"
    }
    
    seriousness_desc = seriousness_descriptions.get(request.seriousness, "balanced")
    
    prompt = f"""You are an email writing assistant. Write a {request.tone.lower()} excuse email.

SCENARIO:
- Category: {request.category}
- Tone: {request.tone}
- Seriousness: {request.seriousness}/5 ({seriousness_desc})
- From: {request.sender_name}
- To: {request.recipient_name}
- Context: {request.eta_when}

INSTRUCTIONS:
Write a complete excuse email that includes:
1. Subject line (catchy and relevant)
2. Greeting (use recipient's name: {request.recipient_name})
3. Brief apology or acknowledgment
4. Creative excuse reason
5. What you'll do next or when you'll arrive/complete
6. Sign-off (use sender's name: {request.sender_name})

IMPORTANT: Return your response as a JSON object with EXACTLY this format:
{{"subject": "Your Subject Here", "body": "Dear {request.recipient_name},\\n\\nYour email body here...\\n\\nBest regards,\\n{request.sender_name}"}}

Make the email {seriousness_desc} and appropriate for a {request.category.lower()} situation.

RESPOND WITH ONLY THE JSON OBJECT - NO OTHER TEXT OR EXPLANATION."""
    
    return prompt


async def call_databricks_llm(prompt: str) -> dict:
    """Call Databricks Model Serving endpoint"""
    
    if not DATABRICKS_API_TOKEN:
        raise HTTPException(
            status_code=500,
            detail="DATABRICKS_API_TOKEN not configured. Please set it in environment variables or .env file."
        )
    
    headers = {
        "Authorization": f"Bearer {DATABRICKS_API_TOKEN}",
        "Content-Type": "application/json"
    }
    
    # Databricks Model Serving payload format
    payload = {
        "messages": [
            {
                "role": "system",
                "content": "You are a helpful assistant that generates creative excuse emails. You MUST respond with ONLY valid JSON in the format {\"subject\": \"...\", \"body\": \"...\"}. Do not include any other text, explanations, or markdown formatting."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "max_tokens": 800,
        "temperature": 0.7,
        "top_p": 0.95
    }
    
    logger.info(f"Calling Databricks LLM endpoint: {DATABRICKS_ENDPOINT_URL}")
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                DATABRICKS_ENDPOINT_URL,
                headers=headers,
                json=payload
            )
            
            logger.info(f"LLM Response Status: {response.status_code}")
            
            if response.status_code != 200:
                error_text = response.text
                logger.error(f"LLM API Error: {error_text}")
                raise HTTPException(
                    status_code=response.status_code,
                    detail=f"Databricks LLM API error: {error_text}"
                )
            
            response_data = response.json()
            logger.info(f"LLM Response: {json.dumps(response_data, indent=2)}")
            
            return response_data
            
    except httpx.TimeoutException:
        logger.error("LLM request timed out")
        raise HTTPException(status_code=504, detail="LLM request timed out")
    except httpx.RequestError as e:
        logger.error(f"LLM request error: {str(e)}")
        raise HTTPException(status_code=503, detail=f"Failed to connect to LLM service: {str(e)}")


def parse_llm_response(response_data: dict, request: ExcuseRequest) -> ExcuseResponse:
    """Parse LLM response with multiple format support and fallback strategies"""
    
    try:
        content = None
        
        # Try OpenAI-style format: response.choices[0].message.content
        if "choices" in response_data and len(response_data["choices"]) > 0:
            choice = response_data["choices"][0]
            # Check for message.content
            if isinstance(choice, dict) and "message" in choice:
                content = choice["message"].get("content", "")
            # Check for text field
            elif isinstance(choice, dict) and "text" in choice:
                content = choice["text"]
            else:
                content = str(choice)
        
        # Try Databricks-style format: response.predictions[0]
        elif "predictions" in response_data and len(response_data["predictions"]) > 0:
            prediction = response_data["predictions"][0]
            
            # Check if prediction has candidates (Databricks format)
            if isinstance(prediction, dict) and "candidates" in prediction:
                candidates = prediction["candidates"]
                if len(candidates) > 0:
                    content = candidates[0].get("text", candidates[0].get("content", str(candidates[0])))
            else:
                content = prediction
        
        # Try direct content field
        elif "content" in response_data:
            content = response_data["content"]
        
        # Try text field
        elif "text" in response_data:
            content = response_data["text"]
        
        # Try output field
        elif "output" in response_data:
            content = response_data["output"]
        
        # Try result field
        elif "result" in response_data:
            content = response_data["result"]
        
        else:
            content = str(response_data)
        
        logger.info(f"Extracted content type: {type(content)}")
        logger.info(f"Extracted content: {content}")
        
        # If content is already a dict, use it directly
        if isinstance(content, dict):
            if "subject" in content and "body" in content:
                return ExcuseResponse(
                    subject=content["subject"],
                    body=content["body"],
                    success=True
                )
            # Handle reasoning/summary format from Databricks
            elif content.get("type") == "reasoning" and "summary" in content:
                # This is reasoning output, generate a fallback excuse
                logger.warning("Received reasoning format instead of actual output, generating fallback")
                return generate_fallback_excuse(request)
            else:
                # Dict but wrong format, convert to string for fallback
                content = str(content)
        
        # If content is a list, try the first element
        if isinstance(content, list):
            if len(content) > 0:
                if isinstance(content[0], dict) and "subject" in content[0] and "body" in content[0]:
                    return ExcuseResponse(
                        subject=content[0]["subject"],
                        body=content[0]["body"],
                        success=True
                    )
                # Convert list to string for fallback
                content = str(content[0]) if len(content) > 0 else str(content)
            else:
                content = ""
        
        # Ensure content is a string for JSON parsing
        if not isinstance(content, str):
            content = str(content)
        
        # Try to parse as JSON string
        try:
            # Clean up markdown code blocks if present
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            
            parsed = json.loads(content)
            
            if "subject" in parsed and "body" in parsed:
                return ExcuseResponse(
                    subject=parsed["subject"],
                    body=parsed["body"],
                    success=True
                )
        except (json.JSONDecodeError, TypeError) as e:
            logger.warning(f"Failed to parse JSON: {str(e)}, using text fallback")
        
        # Fallback: Generate structured response from plain text
        lines = content.strip().split("\n")
        subject = f"{request.category} - {request.eta_when}"
        body = content.strip()
        
        # Try to extract subject if present
        for i, line in enumerate(lines):
            if line.lower().startswith("subject:"):
                subject = line.split(":", 1)[1].strip()
                body = "\n".join(lines[i+1:]).strip()
                break
        
        return ExcuseResponse(
            subject=subject,
            body=body,
            success=True
        )
        
    except Exception as e:
        logger.error(f"Error parsing LLM response: {str(e)}")
        logger.error(f"Response data type: {type(response_data)}")
        logger.error(f"Response data: {response_data}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to parse LLM response: {str(e)}. Please check server logs for details."
        )


# API Endpoints
@app.post("/api/generate-excuse", response_model=ExcuseResponse)
async def generate_excuse(request: ExcuseRequest):
    """Generate excuse email using Databricks LLM"""
    
    logger.info(f"Generating excuse: {request.dict()}")
    
    try:
        # Build prompt
        prompt = build_excuse_prompt(request)
        
        # Call LLM
        llm_response = await call_databricks_llm(prompt)
        
        # Parse response
        excuse = parse_llm_response(llm_response, request)
        
        logger.info("Successfully generated excuse email")
        return excuse
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")


# Health check endpoints
@app.get("/health")
@app.get("/healthz")
@app.get("/ready")
@app.get("/ping")
async def health_check():
    """Health check endpoint for monitoring"""
    return {
        "status": "healthy",
        "service": "excuse-email-draft-tool",
        "version": "1.0.0",
        "timestamp": time.time()
    }


@app.get("/metrics")
async def metrics():
    """Prometheus-style metrics endpoint"""
    metrics_data = f"""# HELP app_health Application health status
# TYPE app_health gauge
app_health{{service="excuse-email-draft-tool"}} 1

# HELP app_info Application information
# TYPE app_info gauge
app_info{{version="1.0.0",service="excuse-email-draft-tool"}} 1
"""
    return PlainTextResponse(content=metrics_data)


@app.get("/debug")
async def debug_info():
    """Debug endpoint to check environment configuration"""
    return {
        "endpoint_url": DATABRICKS_ENDPOINT_URL,
        "token_configured": bool(DATABRICKS_API_TOKEN),
        "host": HOST,
        "port": PORT,
        "environment": dict(os.environ)
    }


# Serve static files and React app
def get_public_path() -> Path:
    """Get the public directory path with multiple resolution strategies"""
    
    # Try multiple possible locations
    possible_paths = [
        Path(__file__).parent.parent / "public",  # ../public from src/app.py
        Path(__file__).parent / "public",  # ./public from src/
        Path.cwd() / "public",  # ./public from current directory
        Path("/app/public"),  # Container path
    ]
    
    for path in possible_paths:
        if path.exists() and path.is_dir():
            logger.info(f"Found public directory at: {path}")
            return path
    
    logger.warning("Public directory not found, using first candidate")
    return possible_paths[0]


PUBLIC_DIR = get_public_path()

# Try to mount static files if directory exists
if PUBLIC_DIR.exists():
    try:
        app.mount("/public", StaticFiles(directory=str(PUBLIC_DIR)), name="public")
        logger.info(f"Mounted static files from {PUBLIC_DIR}")
    except Exception as e:
        logger.warning(f"Could not mount static files: {e}")


@app.get("/")
async def serve_frontend():
    """Serve React frontend"""
    
    index_file = PUBLIC_DIR / "index.html"
    
    if index_file.exists():
        logger.info(f"Serving index.html from {index_file}")
        return FileResponse(str(index_file))
    else:
        logger.error(f"index.html not found at {index_file}")
        return JSONResponse(
            status_code=404,
            content={
                "error": "Frontend not found",
                "message": "index.html not found. Please ensure public/index.html exists.",
                "searched_path": str(index_file)
            }
        )


# Fallback route for React routing (SPA)
@app.get("/{full_path:path}")
async def serve_spa(full_path: str):
    """Serve SPA for all non-API routes"""
    
    # Skip API routes
    if full_path.startswith("api/"):
        raise HTTPException(status_code=404, detail="API endpoint not found")
    
    index_file = PUBLIC_DIR / "index.html"
    
    if index_file.exists():
        return FileResponse(str(index_file))
    else:
        raise HTTPException(status_code=404, detail="Frontend not found")


if __name__ == "__main__":
    import uvicorn
    
    logger.info(f"Starting server on {HOST}:{PORT}")
    uvicorn.run(
        "app:app",
        host=HOST,
        port=PORT,
        reload=True
    )

