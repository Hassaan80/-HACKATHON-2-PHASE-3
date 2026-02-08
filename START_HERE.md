# Quick Start Guide

## Fixed Issues
✅ Backend routers (auth, todos, chat) are now enabled
✅ Database connection is working
✅ Frontend API URL fixed to use correct port (8000)
✅ Environment variables properly configured

## How to Start the Application

### Option 1: Using the Batch Files (Windows)

1. **Start Backend** (in one terminal):
   ```
   Double-click: start-backend.bat
   ```
   Or manually:
   ```bash
   cd backend
   python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```

2. **Start Frontend** (in another terminal):
   ```
   Double-click: start-frontend.bat
   ```
   Or manually:
   ```bash
   cd frontend
   npm run dev
   ```

### Option 2: Manual Start

**Backend Terminal:**
```bash
cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

**Frontend Terminal:**
```bash
cd frontend
npm run dev
```

## Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## Login Page Should Now Work!

The login page was failing because:
1. The backend had all routers commented out (debug mode)
2. The frontend was pointing to the wrong port (8001 instead of 8000)

Both issues are now fixed. You should be able to:
- ✅ Sign up for a new account
- ✅ Log in with existing credentials
- ✅ Access the todo list
- ✅ Use the AI chat assistant

## Troubleshooting

If you still can't log in:

1. **Check if backend is running**:
   Open http://localhost:8000/health in your browser
   Should return: `{"status":"ok","message":"Backend is running"}`

2. **Check console for errors**:
   - Open browser DevTools (F12)
   - Look at Console and Network tabs
   - Look for any red errors

3. **Verify environment variables**:
   ```bash
   cd backend
   python -c "import os; from dotenv import load_dotenv; load_dotenv(); print('DB:', 'OK' if os.getenv('DATABASE_URL') else 'MISSING'); print('KEY:', 'OK' if os.getenv('SECRET_KEY') else 'MISSING')"
   ```

## What Changed

### backend/main.py
- ✅ Uncommented database import and table creation
- ✅ Enabled all routers (auth, todos, chat)
- ✅ Removed debug mode restrictions

### backend/.env
- ✅ Fixed formatting issues
- ✅ All required environment variables present

### frontend/.env.local
- ✅ Changed API URL from port 8001 to 8000
