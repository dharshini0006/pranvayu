# 🌬️ PranVayu — AI Air Quality & Health Advisor for Chennai

An AI-powered air quality and personal health advisor built for Chennai residents.

## Features
- Real-time AQI data from OpenAQ for 50+ Chennai areas
- Zone-adjusted AQI (industrial / traffic / residential)
- Personalised health advice based on user profile
- Tamil and English language support
- RAG pipeline grounded in WHO and TNPCB guidelines
- Zero server-side health data storage

## Tech Stack
- FastAPI + Python backend
- Groq LLaMA 3.3 70B (LLM)
- LangChain + FAISS (RAG pipeline)
- OpenAQ + OpenWeather APIs
- Vanilla JavaScript frontend

## SDG Alignment
- SDG 3 — Good Health and Well-being
- SDG 11 — Sustainable Cities and Communities
- SDG 13 — Climate Action

## Setup
1. Clone the repo
2. Create a virtual environment and install dependencies:
3. Create a `.env` file with your API keys:
GROQ_API_KEY=your_key
WEATHER_API_KEY=your_key
4. Build the RAG index:
python -c "from rag import build_rag; build_rag()"
5. Run the server:
uvicorn main:app --reload
6. Open `http://127.0.0.1:8000/static/index.html`

## Built by
Dharshini — 1M1B AI for Sustainability Virtual Internship | IBM SkillsBuild & AICTE
