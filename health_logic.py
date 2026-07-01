INDUSTRIAL_ZONES = [
    'manali', 'ambattur', 'thiruvottiyur', 'ennore', 'kathivakkam',
    'madhavaram', 'padi', 'korattur', 'vyasarpadi'
]

HEAVY_TRAFFIC_ZONES = [
    'anna salai', 'mount road', 'koyambedu', 'guindy', 'chromepet',
    'tambaram', 'perambur', 'central', 'egmore', 'broadway', 'tondiarpet'
]

RESIDENTIAL_ZONES = [
    'adyar', 'besant nagar', 'thiruvanmiyur', 'velachery', 'sholinganallur',
    'thoraipakkam', 'pallikaranai', 'medavakkam', 'nanganallur', 'pallavaram',
    'anna nagar', 'mogappair', 'villivakkam', 'kolathur', 'nungambakkam',
    'mylapore', 'royapettah', 'alwarpet', 'porur', 'virugambakkam',
    'vadapalani', 'ashok nagar', 'kk nagar'
]

def get_zone_context(area: str):
    area_lower = area.lower()
    for z in INDUSTRIAL_ZONES:
        if z in area_lower:
            return {
                "type": "industrial",
                "modifier": 20,
                "note": f"{area} is near industrial corridors. Actual PM2.5 may be 15-25 units higher than station reading."
            }
    for z in HEAVY_TRAFFIC_ZONES:
        if z in area_lower:
            return {
                "type": "traffic",
                "modifier": 10,
                "note": f"{area} is a high-traffic zone. Vehicle emissions may add 8-15 units to station AQI."
            }
    for z in RESIDENTIAL_ZONES:
        if z in area_lower:
            return {
                "type": "residential",
                "modifier": -5,
                "note": f"{area} is residential. Air quality is typically slightly better than station reading."
            }
    return {
        "type": "general",
        "modifier": 0,
        "note": f"Showing nearest Chennai monitoring station data for {area}."
    }

def get_aqi_risk(aqi, modifier=0):
    adjusted = aqi + modifier
    if adjusted <= 50:
        return "Good", "Air quality is satisfactory. Safe for all activities."
    elif adjusted <= 100:
        return "Moderate", "Acceptable air quality. Sensitive individuals should limit prolonged outdoor exposure."
    elif adjusted <= 150:
        return "Unhealthy for Sensitive Groups", "People with asthma or heart conditions should avoid outdoor exertion."
    elif adjusted <= 200:
        return "Unhealthy", "Everyone may experience health effects. Avoid outdoor activity during peak hours."
    elif adjusted <= 300:
        return "Very Unhealthy", "Health alert. Avoid all outdoor activity. Wear N95 mask if going out is unavoidable."
    else:
        return "Hazardous", "Emergency conditions. Stay indoors. Keep windows closed."

def get_commute_advice(aqi, condition, zone_type="general", modifier=0):
    adjusted = aqi + modifier
    advice = []
    if zone_type == "industrial":
        advice.append("Industrial zone — wear N95 mask even on moderate AQI days.")
    if zone_type == "traffic":
        advice.append("High traffic area — avoid peak hours (8–10 AM, 6–8 PM) for outdoor activity.")
    if adjusted > 100 and condition in ["asthma", "heart"]:
        advice.append("Wear an N95 mask before stepping outside.")
        advice.append("Avoid two-wheeler commute during morning peak hours.")
    if adjusted > 150:
        advice.append("Use inner roads instead of main corridors like Anna Salai or Mount Road.")
    if adjusted <= 100 and zone_type == "residential":
        advice.append("Air quality in your area is acceptable for commuting today.")
    if not advice:
        advice.append("No special precautions needed for your area and profile today.")
    return advice

def get_best_outdoor_window(aqi, modifier=0):
    adjusted = aqi + modifier
    if adjusted <= 100:
        return "Any time today is suitable for outdoor activity."
    elif adjusted <= 150:
        return "Best window: 11 AM – 4 PM. Avoid early morning and evening hours."
    else:
        return "Avoid outdoor activity today if possible. If necessary, go out between 12 PM – 2 PM only."