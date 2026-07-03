# DBT-Scheme-Chatbot - Complete Integration Guide

## 🎯 Project Overview
This is a full-stack application connecting:
- **Frontend**: React + Vite (Port 5173)
- **Backend**: Spring Boot REST API (Port 8080)
- **RAG Pipeline**: Python Flask Service (Port 8000)
- **Database**: PostgreSQL (Port 5432)

---

## 📋 Prerequisites

### Required Software
1. **Java 17+** - [Download](https://www.oracle.com/java/technologies/downloads/)
   ```powershell
   java -version
   ```

2. **Python 3.8+** - [Download](https://www.python.org/downloads/)
   ```powershell
   python --version
   ```

3. **Node.js & npm** - [Download](https://nodejs.org/)
   ```powershell
   npm --version
   ```

4. **PostgreSQL 14+** - [Download](https://www.postgresql.org/download/)
   ```powershell
   psql --version
   ```

5. **Maven 3.8+** (for Backend)
   ```powershell
   mvn --version
   ```

---

## 🗄️ Step 1: Setup PostgreSQL Database

### Create Database & User

```sql
-- Open PostgreSQL with psql
psql -U postgres

-- Create database
CREATE DATABASE dbt_assistant;

-- Create user
CREATE USER dbt_user WITH PASSWORD 'postgres';

-- Grant privileges
ALTER ROLE dbt_user SET client_encoding TO 'utf8';
ALTER ROLE dbt_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE dbt_user SET default_transaction_deferrable TO on;
ALTER ROLE dbt_user SET default_transaction_read_only TO off;
GRANT ALL PRIVILEGES ON DATABASE dbt_assistant TO dbt_user;

-- Connect to the database
\c dbt_assistant

-- Grant schema privileges
GRANT ALL ON SCHEMA public TO dbt_user;

-- Exit
\q
```

### Verify Connection
```powershell
psql -U dbt_user -d dbt_assistant -h localhost
```

---

## 🐍 Step 2: Setup RAG Pipeline (Python)

Navigate to the RAG pipeline directory:

```powershell
cd ai_rag_pipeline
```

### Create Virtual Environment (Optional but Recommended)
```powershell
python -m venv venv
venv\Scripts\activate
```

### Install Dependencies
```powershell
pip install -r requirements.txt
```

### Test RAG Service
```powershell
python app.py
```

Access test endpoints:
- Health Check: http://localhost:8000/health
- Test Query: http://localhost:8000/test
- Schema Info: http://localhost:8000/schema

Press `Ctrl+C` to stop and continue to next steps.

---

## ☕ Step 3: Setup Backend (Java Spring Boot)

Navigate to backend directory:

```powershell
cd backend
```

### Build Backend
```powershell
mvn clean install
```

### Configure Database (if needed)
Edit: `src/main/resources/application.properties`
```properties
spring.datasource.url=jdbc:postgresql://localhost:5432/dbt_assistant
spring.datasource.username=dbt_user
spring.datasource.password=postgres
```

### Run Backend
```powershell
mvn spring-boot:run
```

Backend runs on: http://localhost:8080

Verify:
- Swagger Docs: http://localhost:8080/swagger-ui.html (if available)
- Health: http://localhost:8080/actuator/health

---

## ⚛️ Step 4: Setup Frontend (React + Vite)

Navigate to project root:

```powershell
cd . (back to root)
```

### Install Dependencies
```powershell
npm install
```

### Configure API Endpoint (if needed)
Edit: `src/components/ChatBot.jsx`
```javascript
const API_BASE_URL = "http://localhost:8080/api";
```

### Run Frontend
```powershell
npm run dev
```

Frontend runs on: http://localhost:5173

---

## 🚀 Complete Startup (All Services)

### Option 1: Automated Startup Script
Run this from the project root:

```powershell
.\START_ALL.bat
```

This will:
1. Start RAG Pipeline (Port 8000)
2. Start Backend (Port 8080)
3. Start Frontend (Port 5173)
4. Open browser to http://localhost:5173

### Option 2: Manual Startup (Separate Terminals)

**Terminal 1 - RAG Service:**
```powershell
cd ai_rag_pipeline
python app.py
```

**Terminal 2 - Backend:**
```powershell
cd backend
mvn spring-boot:run
```

**Terminal 3 - Frontend:**
```powershell
npm run dev
```

---

## 🔌 API Endpoints

### Chat API
```
POST /api/chat/ask
Content-Type: application/json

{
  "question": "Tell me about education schemes"
}

Response:
{
  "question": "Tell me about education schemes",
  "answer": "...",
  "timestamp": "2026-06-08 10:30:45"
}
```

### Chat History
```
GET /api/chat/history
Authorization: Bearer <token>

Response:
[
  {
    "question": "...",
    "answer": "...",
    "timestamp": "..."
  }
]
```

### RAG Service
```
POST /chat
Content-Type: application/json

{
  "question": "What are farmer schemes?"
}

Response:
{
  "question": "...",
  "answer": "...",
  "timestamp": "...",
  "chunks_searched": 156
}
```

---

## 📊 Database Schema

### Users Table
```sql
CREATE TABLE users (
  id BIGSERIAL PRIMARY KEY,
  email VARCHAR(100) UNIQUE NOT NULL,
  password VARCHAR(255) NOT NULL,
  name VARCHAR(50) NOT NULL,
  role VARCHAR(20) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Chat History Table
```sql
CREATE TABLE chat_history (
  id BIGSERIAL PRIMARY KEY,
  user_id BIGINT REFERENCES users(id),
  question TEXT NOT NULL,
  answer TEXT NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## 🔧 Troubleshooting

### PostgreSQL Connection Error
```
ERROR: could not connect to database server
```
- Ensure PostgreSQL is running: `pg_ctl -D "C:\Program Files\PostgreSQL\14\data" start`
- Check port 5432 is available
- Verify username and password in application.properties

### RAG Service Port Already in Use
```
Address already in use
```
- Kill process on port 8000: `netstat -ano | findstr :8000`
- Then: `taskkill /PID <PID> /F`
- Or change port in `ai_rag_pipeline/app.py`: Change `port=8000` to another port

### Backend Maven Build Fails
```
[ERROR] COMPILATION ERROR
```
- Clear cache: `mvn clean`
- Check Java version: `java -version` (must be 17+)
- Update Maven: `mvn --version`

### Frontend Port Already in Use
```
EADDRINUSE: address already in use :::5173
```
- Kill process: `netstat -ano | findstr :5173`
- Then: `taskkill /PID <PID> /F`
- Or check `vite.config.js` for port configuration

### CORS Errors in Browser Console
```
Access to XMLHttpRequest blocked by CORS policy
```
- Verify backend CORS config in `backend/src/main/java/config/CorsConfig.java`
- Ensure `http://localhost:5173` is in allowed origins
- Clear browser cache and restart

### RAG Service Not Finding Chunks
```
I couldn't find relevant information
```
- Verify chunks exist in: `ai_rag_pipeline/chunks/`
- Check folder has `.txt` files
- Look at `main.py` to regenerate chunks from PDFs if needed

---

## 📈 Testing the Integration

### Test Chat Flow
1. Open http://localhost:5173
2. Click chat icon
3. Ask: "What are scholarship schemes?"
4. Verify:
   - Request sent to backend (http://localhost:8080)
   - Backend calls RAG service (http://localhost:8000)
   - Response displayed in chat

### Test Database
```powershell
psql -U dbt_user -d dbt_assistant -h localhost
SELECT * FROM chat_history;
SELECT * FROM users;
```

### Test APIs with curl
```powershell
# Test RAG Service
curl -X POST http://localhost:8000/chat `
  -H "Content-Type: application/json" `
  -d '{"question": "farmer schemes"}'

# Test Backend
curl -X POST http://localhost:8080/api/chat/ask `
  -H "Content-Type: application/json" `
  -d '{"question": "education schemes"}'
```

---

## 📁 Project Structure

```
DBT-Scheme-Chatbot/
├── ai_rag_pipeline/          # Python RAG Service
│   ├── app.py               # Flask API
│   ├── main.py              # PDF processing
│   ├── requirements.txt      # Python dependencies
│   ├── chunks/              # Text chunks
│   ├── extracted_text/      # Extracted PDFs
│   └── Schemes/             # Original PDFs
│
├── backend/                  # Java Spring Boot
│   ├── src/main/
│   │   ├── java/
│   │   │   └── com/tripura/dbtassistant/
│   │   │       ├── DbtAssistantApplication.java
│   │   │       ├── config/     # CORS, WebClient config
│   │   │       ├── controller/ # REST endpoints
│   │   │       ├── service/    # Business logic
│   │   │       ├── model/      # DTOs & Entities
│   │   │       ├── repository/ # Database
│   │   │       └── exception/  # Error handling
│   │   └── resources/
│   │       └── application.properties
│   ├── pom.xml
│   └── mvnw
│
├── src/                      # React Frontend
│   ├── components/
│   │   └── ChatBot.jsx      # Main chat component
│   ├── App.jsx
│   ├── main.jsx
│   └── index.css
│
├── vite.config.js
├── package.json
├── START_ALL.bat            # Startup script
├── SETUP.md                 # This file
└── index.html
```

---

## 🎓 Key Features

✅ **Full-Stack Integration**
- Frontend connects to Backend
- Backend connects to RAG Service
- RAG Service uses chunked documents
- All data persisted in PostgreSQL

✅ **Real-time Chat**
- Instant messaging UI
- Typing indicators
- Loading states
- Error handling

✅ **RAG-Powered Responses**
- Document-based answers
- Keyword search from chunks
- Fallback to RAG if backend down

✅ **Database Persistence**
- Chat history saved
- User management ready
- Extensible schema

---

## 📝 Next Steps

1. **User Authentication**
   - Implement JWT tokens
   - Add login/registration endpoints
   - Secure API endpoints

2. **Advanced RAG**
   - Implement semantic search (embedding-based)
   - Add LangChain integration
   - Use OpenAI/Hugging Face models

3. **Admin Dashboard**
   - Manage schemes
   - View analytics
   - User management

4. **Deployment**
   - Containerize with Docker
   - Deploy to AWS/Azure
   - Setup CI/CD pipeline

---

## 📞 Support

For issues or questions:
1. Check troubleshooting section above
2. Review logs in each terminal
3. Verify all services are running on correct ports
4. Check database connection

---

**Created:** 2026-06-08
**Last Updated:** 2026-06-08
**Version:** 1.0.0
