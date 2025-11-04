# Port 8000 Already In Use? - Quick Solutions

## ✅ Fixed! Three Easy Options:

### 🌟 Option 1: Auto-Detect Port (RECOMMENDED)
Automatically finds an available port (8000, 8001, 8002, 8003, 8080, or 8081):

```bash
cd /Users/monica.alvarezvicente/aibootcamp/excuse-gen-app
./start-auto.sh
```

**Advantage**: Never worry about port conflicts again!

---

### 🚀 Option 2: Use Port 8001
Starts the server on port 8001:

```bash
cd /Users/monica.alvarezvicente/aibootcamp/excuse-gen-app
./start-8001.sh
```

Then open: **http://localhost:8001**

---

### 🔄 Option 3: Free Up Port 8000
Kill whatever's using port 8000, then use the original script:

```bash
# Kill the process on port 8000
lsof -ti:8000 | xargs kill -9

# Now start normally
cd /Users/monica.alvarezvicente/aibootcamp/excuse-gen-app
./start.sh
```

Then open: **http://localhost:8000**

---

## 🔍 Diagnose Port Issues

### Check what's using port 8000:
```bash
lsof -i :8000
```

### Check what's using port 8001:
```bash
lsof -i :8001
```

### See all your available start scripts:
```bash
cd /Users/monica.alvarezvicente/aibootcamp/excuse-gen-app
ls -lh start*.sh
```

You have:
- `start.sh` - Standard (port 8000)
- `start-8001.sh` - Alternative (port 8001)
- `start-auto.sh` - Smart auto-detection (tries multiple ports)

---

## ⚡ Quick Start (Choose One)

```bash
cd /Users/monica.alvarezvicente/aibootcamp/excuse-gen-app

# Auto-detect (recommended)
./start-auto.sh

# OR use port 8001
./start-8001.sh

# OR use port 8000 (original)
./start.sh
```

---

## 📱 After Starting

The terminal will show you which port it's using. Open that URL in your browser:
- http://localhost:8000 (if using start.sh)
- http://localhost:8001 (if using start-8001.sh)  
- http://localhost:XXXX (if using start-auto.sh - it will tell you the port)

---

## ⚠️ Don't Forget!

Before running any script, make sure you've added your Databricks credentials to `.env`:

```bash
cd /Users/monica.alvarezvicente/aibootcamp/excuse-gen-app
nano .env  # or code .env, or vim .env
```

Update:
- `DATABRICKS_API_TOKEN=your_actual_token_here`

---

**Problem solved!** 🎉

