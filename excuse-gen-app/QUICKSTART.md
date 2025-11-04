# Quick Start Guide

Get the Excuse Email Draft Tool running in 3 minutes!

## 🚀 Option 1: Automated Setup (Easiest)

### Standard Port (8000)
```bash
cd excuse-gen-app
./start.sh
```

### Alternative Port (8001) - Use if port 8000 is busy
```bash
cd excuse-gen-app
./start-8001.sh
```

### Auto-detect Available Port (Recommended)
```bash
cd excuse-gen-app
./start-auto.sh
```

The script will:
1. Check Python installation
2. Create `.env` file if needed
3. Install dependencies
4. Start the server on an available port

If it's your first run, you'll need to edit `.env` with your credentials, then run the script again.

## 📝 Option 2: Manual Setup

### Step 1: Install Dependencies
```bash
cd excuse-gen-app
pip install -r requirements.txt
```

### Step 2: Configure Environment
Create a `.env` file:
```bash
cp .env.example .env
```

Edit `.env` and add your credentials:
```
DATABRICKS_API_TOKEN=dapi1234567890abcdef
DATABRICKS_ENDPOINT_URL=https://dbc-32cf6ae7-cf82.staging.cloud.databricks.com/serving-endpoints/databricks-gpt-oss-120b/invocations
```

### Step 3: Start the Server
```bash
python -m uvicorn src.app:app --host 0.0.0.0 --port 8000 --reload
```

### Step 4: Open Your Browser
Navigate to: **http://localhost:8000**

## ✅ Verify It's Working

1. Open http://localhost:8000
2. You should see the "Excuse Email Draft Tool" interface
3. Fill in the form:
   - Category: Running Late
   - Tone: Playful
   - Seriousness: 3
   - Recipient Name: Alex
   - Your Name: Mona
   - ETA/When: 15 minutes
4. Click "Generate Excuse"
5. You should see a generated email within a few seconds

## 🔧 Troubleshooting

### Can't connect to server / Port already in use
```bash
# Option 1: Use the auto-detect port script (easiest)
./start-auto.sh

# Option 2: Use port 8001 instead
./start-8001.sh

# Option 3: Check what's using port 8000
lsof -i :8000

# Option 4: Kill the process on port 8000
lsof -ti:8000 | xargs kill -9

# Option 5: Use a custom port manually
source venv/bin/activate
python -m uvicorn src.app:app --host 0.0.0.0 --port 8002 --reload
```

### Missing dependencies
```bash
pip install --upgrade -r requirements.txt
```

### DATABRICKS_API_TOKEN not configured
- Make sure `.env` file exists in the project root
- Verify your token is correctly set (no quotes needed)
- Restart the server after editing `.env`

### Frontend not loading
- Check terminal output for any errors
- Verify `public/index.html` exists
- Try clearing browser cache

## 🌐 Test the API Directly

```bash
# Health check
curl http://localhost:8000/health

# Generate excuse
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
```

## 📦 Deploy to Databricks Apps

Once you've tested locally:

```bash
# Configure Databricks CLI (one-time)
databricks configure

# Deploy
databricks apps deploy excuse-gen-app --source-code-path ./excuse-gen-app
```

**Important**: Before deploying, create an App secret in Databricks with key `databricks_token`.

## 🎯 Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Customize prompts in `src/app.py`
- Modify UI in `public/index.html`
- Add new categories or tones

## 💡 Tips

- Use `--reload` flag during development for auto-restart
- Check logs in terminal for debugging
- Test with different seriousness levels (1-5)
- Try all categories and tones to see variety

---

**Ready to generate some creative excuses!** 🎭

