import calendar
from pathlib import Path

import httpx

data_dir = Path(__file__).resolve().parent.parent / "data"
base_url = "http://api.worldweatheronline.com/premium/v1/past-weather.ashx"
year = 2009
for month in range(1, 13):
    start_date = f"{year}-{month:02}-01"
    end_date = f"{year}-{month:02}-{calendar.monthrange(year, month)[1]}"
    params = {
        "key": "25da3e2bb7814e2aa9d160133251410",
        "date": start_date,
        "enddate": end_date,
        "q": "Nottingham,united+kingdom",
        "extra": "utcDateTime",
        "format": "json",
        "tp": "1",
        "includelocation": "yes",
    }

    response = httpx.get(base_url, params=params)
    print(f"status: {response.status_code}, headers: {response.headers}")

    date_split = start_date.split("-")
    with (data_dir / f"{date_split[0]}_{date_split[1]}.txt").open("wb") as content_file:
        content_file.write(response.content)
