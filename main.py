from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests
import os
from dotenv import load_dotenv
from groq import Groq
from geopy.geocoders import Nominatim
from health_logic import get_aqi_risk, get_commute_advice, get_best_outdoor_window, get_zone_context
from rag import load_rag, get_context

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")

groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

rag_db = None

@app.on_event("startup")
def startup():
    global rag_db
    if os.path.exists("faiss_index"):
        rag_db = load_rag()
        print("RAG loaded.")
    else:
        print("No RAG index found.")

class UserRequest(BaseModel):
    lat: float
    lon: float
    zone: str
    age_group: str
    condition: str
    activity: str
    language: str = "English"

def fetch_aqi(lat, lon):
    url = f"https://api.openaq.org/v2/latest?coordinates={lat},{lon}&radius=25000&limit=5&parameter=pm25"
    headers = {"accept": "application/json"}
    try:
        response = requests.get(url, headers=headers, timeout=10)
        data = response.json()
        readings = data["results"]
        if not readings:
            return None
        values = [r["measurements"][0]["value"] for r in readings if r["measurements"]]
        return round(sum(values) / len(values), 1) if values else None
    except:
        return None

def fetch_weather(lat, lon):
    key = os.getenv("WEATHER_API_KEY")
    url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={key}&units=metric"
    try:
        response = requests.get(url, timeout=10)
        data = response.json()
        return {
            "temp": data["main"]["temp"],
            "humidity": data["main"]["humidity"],
            "wind_speed": data["wind"]["speed"],
            "description": data["weather"][0]["description"]
        }
    except:
        return {"temp": 30, "humidity": 80, "wind_speed": 1.0, "description": "partly cloudy"}

@app.post("/analyze")
def analyze(req: UserRequest):
    aqi = fetch_aqi(req.lat, req.lon)
    if aqi is None:
        aqi = 120

    weather = fetch_weather(req.lat, req.lon)

    zone_ctx = get_zone_context(req.zone)
    modifier = zone_ctx["modifier"]
    adjusted_aqi = round(aqi + modifier, 1)

    risk_level, risk_desc = get_aqi_risk(aqi, modifier)
    commute = get_commute_advice(aqi, req.condition, zone_ctx["type"], modifier)
    outdoor_window = get_best_outdoor_window(aqi, modifier)

    context = ""
    if rag_db:
        context = get_context(f"air quality health effects AQI {adjusted_aqi}", rag_db)

    lang_instruction = "Respond entirely in Tamil." if req.language == "Tamil" else "Respond in English."

    prompt = f"""
You are PranVayu, a Chennai air quality health assistant.

Location: {req.zone} ({zone_ctx['type']} zone)
Estimated AQI: {adjusted_aqi} — {risk_level}
User: {req.age_group}, condition: {req.condition}, activity: {req.activity}
Weather: {weather['description']}, {weather['temp']}°C, humidity {weather['humidity']}%
Zone note: {zone_ctx['note']}

Give exactly 3 short sentences:
1. Health risk today for this user in {req.zone}
2. Best time to go outside
3. One commute tip specific to {req.zone}

Be direct and specific. No greetings. No bullet points. {lang_instruction}
"""

    response = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1024
    )

    advice = response.choices[0].message.content

    return {
        "aqi": adjusted_aqi,
        "station_aqi": aqi,
        "zone_note": zone_ctx["note"],
        "zone_type": zone_ctx["type"],
        "risk_level": risk_level,
        "risk_description": risk_desc,
        "outdoor_window": outdoor_window,
        "commute_tips": commute,
        "ai_advice": advice,
        "weather": weather,
        "source": "OpenAQ + OpenWeatherMap + WHO Guidelines + Zone Classification",
        "disclaimer": "AI-generated guidance. Estimated AQI adjusted for local zone type. Not medical advice."
    }

@app.get("/geocode")
def geocode(area: str):
    geolocator = Nominatim(user_agent="pranvayu")
    location = geolocator.geocode(f"{area}, Chennai, Tamil Nadu, India")
    if location:
        return {
            "lat": location.latitude,
            "lon": location.longitude,
            "display_name": location.address
        }
    return {"error": "Area not found"}

@app.get("/")
def root():
    return {"message": "PranVayu API is running"}