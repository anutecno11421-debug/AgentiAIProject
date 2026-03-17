# Agentic AI Test Platform

```
agentic-platform/
├── backend/    ← FastAPI Python server
└── frontend/   ← React dashboard (Vite)
```

---

## ▶ Run Backend

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Mac/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright browser
playwright install chromium

# Set API key
copy .env.example .env       # Windows
cp .env.example .env         # Mac/Linux
# Open .env → set: ANTHROPIC_API_KEY=sk-ant-your-key-here

# Start server
python main.py
```
→ Backend running at: http://localhost:8000  
→ Swagger API docs:   http://localhost:8000/docs

---

## ▶ Run Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```
→ Dashboard running at: http://localhost:5173
