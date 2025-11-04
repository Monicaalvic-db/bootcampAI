# Deployment Checklist

Use this checklist to ensure successful deployment to Databricks Apps.

## ✅ Pre-Deployment Checklist

### Local Testing
- [ ] Application runs successfully locally (`python -m uvicorn src.app:app --host 0.0.0.0 --port 8000`)
- [ ] Frontend loads at http://localhost:8000
- [ ] Can generate excuse emails successfully
- [ ] All form inputs work correctly
- [ ] Copy to clipboard functionality works
- [ ] Health check endpoint responds (`curl http://localhost:8000/health`)
- [ ] API endpoint responds correctly (`curl -X POST http://localhost:8000/api/generate-excuse`)

### Code Quality
- [ ] No hardcoded secrets in any files
- [ ] `.env` file is in `.gitignore` (✅ Already configured)
- [ ] All dependencies listed in `requirements.txt`
- [ ] `app.yaml` uses `valueFrom` for secrets (✅ Already configured)
- [ ] Port is set to 8000 (✅ Already configured)
- [ ] Host is set to 0.0.0.0 (✅ Already configured)

### File Size Check
- [ ] All files under 10MB (Databricks Apps limit)
```bash
find . -type f -size +10M
```

## 📋 Databricks Configuration

### Prerequisites
- [ ] Databricks workspace has Apps enabled
- [ ] Have workspace admin permissions or Apps permission
- [ ] Databricks CLI installed and configured
- [ ] Have a valid personal access token

### Databricks CLI Setup
```bash
# Install Databricks CLI (if not already installed)
pip install databricks-cli

# Configure CLI
databricks configure --host https://your-workspace.cloud.databricks.com
# Enter your token when prompted
```

### Model Serving Setup
- [ ] Model Serving endpoint is accessible
- [ ] Endpoint URL is correct in `app.yaml`
- [ ] Token has permission to access Model Serving
- [ ] Test endpoint with curl:
```bash
curl -H "Authorization: Bearer YOUR_TOKEN" \
     -H "Content-Type: application/json" \
     YOUR_ENDPOINT_URL
```

## 🔐 Secret Configuration

### Create App Secret
- [ ] Navigate to Databricks workspace UI
- [ ] Go to Apps section
- [ ] Create secret with:
  - **Key**: `databricks_token`
  - **Value**: Your Databricks personal access token
  - **Scope**: Your app name (`excuse-gen-app`)

### Verify Secret
```bash
# List app secrets (if supported by CLI)
databricks apps secrets list excuse-gen-app
```

## 🚀 Deployment Steps

### 1. Prepare for Deployment
```bash
cd excuse-gen-app
```

### 2. Verify app.yaml
```bash
cat app.yaml
# Ensure command array format is correct
# Ensure env variables reference correct secret
```

### 3. Deploy Application
```bash
databricks apps deploy excuse-gen-app --source-code-path .
```

### 4. Check Deployment Status
```bash
# List apps
databricks apps list

# Get app details
databricks apps get excuse-gen-app

# View logs
databricks apps logs excuse-gen-app
```

### 5. Get App URL
```bash
databricks apps get excuse-gen-app | grep url
```

## 🧪 Post-Deployment Testing

### Basic Tests
- [ ] App URL is accessible
- [ ] Frontend loads correctly
- [ ] No 404 errors in browser console
- [ ] Health check works: `https://your-app-url/health`

### Functional Tests
- [ ] Can generate excuse with all categories
- [ ] Can generate excuse with all tones
- [ ] Seriousness slider works (test levels 1-5)
- [ ] Copy to clipboard works
- [ ] Clear button resets form
- [ ] Error messages display correctly

### API Tests
```bash
# Replace YOUR_APP_URL with actual URL
curl https://YOUR_APP_URL/health

curl -X POST https://YOUR_APP_URL/api/generate-excuse \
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

## 🐛 Troubleshooting

### App Won't Start
**Check logs:**
```bash
databricks apps logs excuse-gen-app --follow
```

**Common Issues:**
- Secret not configured → Create `databricks_token` secret
- Wrong port → Must be 8000
- Missing dependencies → Check `requirements.txt`
- File too large → Check file sizes

### App Starts But Doesn't Work

**Check health endpoint:**
```bash
curl https://your-app-url/health
```

**Check debug endpoint:**
```bash
curl https://your-app-url/debug
```

**Common Issues:**
- LLM endpoint unreachable → Verify endpoint URL
- Token invalid → Check secret value
- CORS errors → Already configured in `app.py`

### Frontend Shows 404

**Check:**
- [ ] `public/index.html` exists
- [ ] File path resolution in `app.py`
- [ ] Static file mounting

**Solution:** Review app logs for file path errors

## 📊 Monitoring

### Health Checks
```bash
# Check every minute
watch -n 60 curl https://your-app-url/health

# Check metrics
curl https://your-app-url/metrics
```

### Log Monitoring
```bash
# Follow logs in real-time
databricks apps logs excuse-gen-app --follow

# Get last 100 lines
databricks apps logs excuse-gen-app --tail 100
```

## 🔄 Updating the App

### Update Procedure
1. Make changes locally
2. Test thoroughly
3. Deploy update:
```bash
databricks apps deploy excuse-gen-app --source-code-path .
```
4. Monitor logs during update
5. Test updated app

### Rollback (if needed)
```bash
# Check previous versions
databricks apps versions excuse-gen-app

# Rollback to previous version
databricks apps rollback excuse-gen-app --version PREVIOUS_VERSION
```

## 📝 Success Criteria

Your deployment is successful when:
- ✅ App URL is accessible
- ✅ Frontend loads without errors
- ✅ Can generate excuses for all categories
- ✅ All UI features work (sliders, dropdowns, buttons)
- ✅ Copy to clipboard works
- ✅ Health endpoint returns 200
- ✅ No errors in app logs
- ✅ LLM responses within reasonable time (< 10 seconds)

## 🎯 Performance Benchmarks

Expected performance:
- **Response Time**: 2-5 seconds for excuse generation
- **Health Check**: < 100ms
- **Frontend Load**: < 2 seconds
- **Uptime**: > 99%

## 🔒 Security Checklist

- [ ] No secrets in code
- [ ] Using `valueFrom` for token
- [ ] HTTPS enforced (automatic in Databricks Apps)
- [ ] CORS properly configured
- [ ] Token has minimal required permissions
- [ ] Regular token rotation plan

## 📞 Support Resources

If issues persist:
1. Check Databricks Apps documentation
2. Review application logs carefully
3. Test Model Serving endpoint independently
4. Verify all prerequisites are met
5. Contact Databricks support with:
   - App name
   - Error messages from logs
   - Steps to reproduce issue

## ✨ Optimization Tips

After successful deployment:
- Monitor response times
- Check token usage/limits
- Review logs for patterns
- Consider caching strategies
- Monitor concurrent user load
- Set up alerts for health check failures

---

**Good luck with your deployment!** 🚀

