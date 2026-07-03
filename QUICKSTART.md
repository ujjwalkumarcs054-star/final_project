# DBT-Scheme-Chatbot - Quick Reference Guide

## 🚀 Quick Start (5 Minutes)

### Option 1: Automated (Recommended)
```bash
# From project root, run one of:
.\START_ALL.bat          # Windows CMD
.\START_ALL.ps1          # Windows PowerShell
./START_ALL.sh           # Linux/Mac (coming soon)
```

### Option 2: Manual (3 Terminals)

**Terminal 1 - Database** (Windows PowerShell)
```powershell
# Start PostgreSQL (already installed service) - it usually auto-starts
# Verify:
psql -U dbt_user -d dbt_assistant -c "SELECT 1"
# Should show: 1
```

**Terminal 2 - RAG Service** (Python)
```bash
cd ai_rag_pipeline
pip install -r requirements.txt  # First time only
python app.py
# Should show: Running on http://127.0.0.1:8000
```

**Terminal 3 - Backend** (Java)
```bash
cd backend
mvn spring-boot:run
# Should show: Started DbtAssistantApplication in X.XXX seconds
```

**Terminal 4 - Frontend** (React)
```bash
npm install    # First time only
npm run dev
# Should show: VITE v5.3.1 Local: http://localhost:5173/
```

---

## ✅ Verification Checklist

After startup, verify all services:

- [ ] **Database**: `psql -U dbt_user -d dbt_assistant -c "\dt"`
- [ ] **RAG Service**: Open http://localhost:8000/health
- [ ] **Backend**: Open http://localhost:8080/actuator/health
- [ ] **Frontend**: Open http://localhost:5173
- [ ] **Chat**: Click chat icon and send message

---

## 📍 Service Ports & URLs

| Service | Port | URL | Health Check |
|---------|------|-----|--------------|
| Frontend | 5173 | http://localhost:5173 | Page loads |
| Backend | 8080 | http://localhost:8080 | /actuator/health |
| RAG Service | 8000 | http://localhost:8000 | /health |
| Database | 5432 | localhost:5432 | `psql -U dbt_user -d dbt_assistant` |

---

## 🔑 Database Credentials

```
Host: localhost
Port: 5432
Database: dbt_assistant
Username: dbt_user
Password: postgres
```

---

## 🐛 Common Issues & Quick Fixes

### "Port Already in Use"
```powershell
# Find and kill process
netstat -ano | findstr :PORT_NUMBER
taskkill /PID PID_NUMBER /F
```

### "Could not connect to database"
```powershell
# Check PostgreSQL is running
# Windows Services: pgAdmin 4 or PostgreSQL
# Or restart:
pg_ctl -D "C:\Program Files\PostgreSQL\14\data" restart
```

### "Module not found" (Python)
```bash
pip install -r requirements.txt --upgrade
```

### "Cannot find mvn command"
```bash
# Add Maven to PATH or use full path:
# Windows: C:\apache-maven\bin\mvn spring-boot:run
```

### "CORS Error" in Browser
- Backend running? Check http://localhost:8080
- Frontend running? Check http://localhost:5173
- Clear browser cache and restart

### "ChatBot not responding"
1. Check console for errors (F12)
2. Check backend logs
3. Check RAG service: http://localhost:8000/test
4. Restart all services

---

## 📊 Testing APIs with PowerShell

### Test RAG Service
```powershell
$body = @{question="Tell me about farmer schemes"} | ConvertTo-Json
Invoke-RestMethod -Uri http://localhost:8000/chat `
  -Method POST `
  -ContentType "application/json" `
  -Body $body
```

### Test Backend
```powershell
$body = @{question="What are education schemes?"} | ConvertTo-Json
$headers = @{
  "Content-Type" = "application/json"
  "Authorization" = "Bearer dbt-user"
}
Invoke-RestMethod -Uri http://localhost:8080/api/chat/ask `
  -Method POST `
  -Headers $headers `
  -Body $body
```

---

## 📂 Key File Locations

- **Frontend Config**: `src/components/ChatBot.jsx` (Line: `const API_BASE_URL`)
- **Backend Config**: `backend/src/main/resources/application.properties`
- **RAG Config**: `ai_rag_pipeline/app.py` (Line: `port=8000`)
- **Database Chunks**: `ai_rag_pipeline/chunks/`
- **Build Output**: `backend/target/`, `dist/`

---

## 🎯 Common Workflows

### Restart a Service
```bash
# Frontend: Ctrl+C in terminal, then: npm run dev
# Backend: Ctrl+C, then: mvn spring-boot:run
# RAG: Ctrl+C, then: python app.py
```

### Clear Caches
```bash
# Frontend
rm -r node_modules dist
npm install

# Backend
mvn clean
mvn clean install

# Python
pip cache purge
pip install -r requirements.txt --force-reinstall
```

### Database Reset
```sql
-- Connect as admin
psql -U postgres

-- Drop and recreate
DROP DATABASE IF EXISTS dbt_assistant;
CREATE DATABASE dbt_assistant OWNER dbt_user;

-- Connect and verify
\c dbt_assistant
\dt  -- Should be empty
```

---

## 📞 Help Resources

1. **SETUP.md** - Detailed setup guide
2. **Backend Swagger** - http://localhost:8080/swagger-ui.html
3. **RAG Health** - http://localhost:8000/health
4. **Frontend Logs** - Browser console (F12)
5. **Backend Logs** - Terminal where `mvn spring-boot:run` is running
6. **RAG Logs** - Terminal where `python app.py` is running

---

## 🔄 Typical Development Workflow

```
1. Start services: .\START_ALL.bat
   ↓
2. Edit frontend: src/components/ChatBot.jsx
   ↓
3. Save → Auto-reload in browser (Vite)
   ↓
4. Test in chat: Type message, see response
   ↓
5. Check console: F12 → Console tab
   ↓
6. If API changes, restart backend: Ctrl+C, mvn spring-boot:run
   ↓
7. Check database: psql or pgAdmin
```

---

**Version**: 1.0.0  
**Last Updated**: 2026-06-08
