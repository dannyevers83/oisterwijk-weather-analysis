from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import matplotlib
import pandas as pd
import requests

# Use a non-interactive renderer so the script also works without a desktop.
matplotlib.use("Agg")
from matplotlib import dates, pyplot as plt


def main():
    # Request the last seven complete calendar days in Oisterwijk.
    timezone = "Europe/Amsterdam"
    yesterday = datetime.now(ZoneInfo(timezone)).date() - timedelta(days=1)
    first_day = yesterday - timedelta(days=6)
    response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": 51.580872,
            "longitude": 5.198030,
            "start_date": first_day.isoformat(),
            "end_date": yesterday.isoformat(),
            "daily": "temperature_2m_max,temperature_2m_min",
            "timezone": timezone,
        },
        timeout=15,
    )
    response.raise_for_status()
    daily = response.json()["daily"]

    # Turn the API response into a table and find the midpoint of each day's range.
    weather = pd.DataFrame({
        "date": pd.to_datetime(daily["time"]),
        "max_temp_c": daily["temperature_2m_max"],
        "min_temp_c": daily["temperature_2m_min"],
    })
    weather["midpoint_c"] = (weather["max_temp_c"] + weather["min_temp_c"]) / 2

    # Plot the temperatures and save both the chart and the table.
    figure, axis = plt.subplots(figsize=(10, 5.6), layout="constrained")
    axis.plot(weather["date"], weather["max_temp_c"], "o-", color="#a63824", label="Daily high")
    axis.plot(weather["date"], weather["min_temp_c"], "o-", color="#2457a6", label="Daily low")
    axis.plot(weather["date"], weather["midpoint_c"], "--", color="#176847", label="Midpoint")
    axis.set(title="Oisterwijk weather", xlabel="Date", ylabel="Temperature (°C)")
    axis.xaxis.set_major_locator(dates.DayLocator())
    axis.xaxis.set_major_formatter(dates.DateFormatter("%d %b"))
    axis.grid(axis="y", alpha=0.25)
    axis.legend()

    output_dir = Path(__file__).resolve().parent / "data"
    output_dir.mkdir(exist_ok=True)
    figure.savefig(output_dir / "weather_chart.png", dpi=120)
    plt.close(figure)
    weather.to_csv(output_dir / "oisterwijk_weather.csv", index=False)
    print(f"Average of daily midpoints: {weather['midpoint_c'].mean():.1f} °C")
    print(f"Chart and CSV saved to {output_dir}")


if __name__ == "__main__":
    main()
