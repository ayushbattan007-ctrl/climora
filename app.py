from datetime import datetime
from flask import Flask, render_template, request

import requests
app = Flask(__name__)
def get_condition(code):
    if code == 0:
        return "Sunny"
    elif code in [1, 2, 3]:
        return "Cloudy"
    elif code in [45, 48]:
        return "Foggy"
    elif code in [
        51, 53, 55, 56, 57, 61, 63, 65, 66, 67,
        80, 81, 82
    ]:
        return "Rainy"
    elif code in [71, 73, 75, 77, 85, 86]:
        return "Snowy"
    elif code in [95, 96, 99]:
        return "Thunderstorm"
    else:
        return "Other"

@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        city = request.form.get("city")
        if not city or not city.strip():
            return render_template(
                "index.html",error="Please enter a city name."
                
            )
        print("Selected city:", city)
        url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1"

        response = requests.get(url)
        data = response.json()

        print(data)
        if not data.get("results"):
            return render_template("index.html",error="city not found. plesase enter a valid city name.")
        city_data = data["results"][0]
        city_name = city_data["name"]


       
        latitude = city_data["latitude"]
        longitude = city_data["longitude"]

        print("Latitude:", latitude)
        print("Longitude:", longitude)
        weather_url = (
            f"https://api.open-meteo.com/v1/forecast?"
            f"latitude={latitude}&longitude={longitude}"
           "&current=temperature_2m,relative_humidity_2m,"
           "apparent_temperature,weather_code,wind_speed_10m"
           "&daily=weather_code,temperature_2m_max,"
           "temperature_2m_min"
           "&forecast_days=5"
           "&timezone=auto"
)

        weather_response = requests.get(weather_url)
        weather_data = weather_response.json()
                # Air Quality Index
        aqi_url = (
            "https://air-quality-api.open-meteo.com/v1/air-quality"
            f"?latitude={latitude}&longitude={longitude}"
            "&current=us_aqi"
        )

        try:
            aqi_response = requests.get(aqi_url, timeout=5)
            aqi_data = aqi_response.json()
            aqi = aqi_data["current"]["us_aqi"]
        except (requests.RequestException, KeyError, ValueError):
            aqi = None

        # AQI status
        if aqi is None:
            aqi_status = "Unavailable"
        elif aqi <= 50:
            aqi_status = "Good"
        elif aqi <= 100:
            aqi_status = "Moderate"
        elif aqi <= 150:
            aqi_status = "Unhealthy for sensitive groups"
        elif aqi <= 200:
            aqi_status = "Unhealthy"
        elif aqi <= 300:
            aqi_status = "Very unhealthy"
        else:
            aqi_status = "Hazardous"
        # 5-day weather forecast
        daily = weather_data["daily"]
        forecast = []

        for i in range(len(daily["time"])):
           date = datetime.strptime(
              daily["time"][i], "%Y-%m-%d"
    )

           code = daily["weather_code"][i]

           forecast.append({
              "date": date.strftime("%a, %d %b"),
              "max_temp": daily["temperature_2m_max"][i],
              "min_temp": daily["temperature_2m_min"][i],
              "code": code,
              "condition": get_condition(code)
    })
        print("Total forecast days:", len(forecast))
        print("5-day forecast:", forecast)
        

        current = weather_data["current"]
        temperature = current["temperature_2m"]
        humidity = current["relative_humidity_2m"]
        feels_like = current["apparent_temperature"]
        wind_speed = current["wind_speed_10m"]
        weather_code=weather_data["current"]["weather_code"]
        if weather_code == 0:
            condition = "Sunny"
        elif weather_code in [1, 2, 3]:
            condition = "Cloudy"
        elif weather_code in [45, 48]:
            condition = "Foggy"
        elif weather_code in [51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82]:
            condition = "Rainy"
        elif weather_code in [71, 73, 75, 77, 85, 86]:
            condition = "Snowy"
        elif weather_code in [95, 96, 99]:
            condition = "Thunderstorm"
        else:
            condition = "Other"

        print("Weather code:", weather_code)
        print("Condition:", condition)
        print("Temperature:", current["temperature_2m"])
        print("Humidity:", current["relative_humidity_2m"])
                # Outdoor activity suggestion
        if aqi is None:
            activity = "Check air quality"
            activity_icon = "ℹ️"
        elif aqi > 100:
            activity = "Limit outdoor activity"
            activity_icon = "🏠"
        elif condition in ["Rainy", "Thunderstorm"]:
            activity = "Indoor activities preferred"
            activity_icon = "🌧️"
        elif temperature < 5 or temperature > 35:
            activity = "Use caution outdoors"
            activity_icon = "⚠️"
        else:
            activity = "Suitable for outdoor activities"
            activity_icon = "🌿"

        return render_template(
        "index.html",
        temperature=temperature,
        humidity=humidity,
        feels_like=feels_like,
        wind_speed=wind_speed,
        condition=condition,
        city_name=city_name,
        aqi=aqi,
        aqi_status=aqi_status,
        activity=activity,
        activity_icon=activity_icon,
        forecast=forecast,

    )
    return render_template("index.html")
if __name__ == "__main__":
    app.run(debug=True)