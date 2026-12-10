import calendar
import os
from pathlib import Path

import httpx

DATA_DIR = Path(__file__).resolve().parents[3] / "data"
BASE_URL = "http://api.worldweatheronline.com/premium/v1/past-weather.ashx"


def fetch_history(year: int, api_key: str | None = None) -> None:
    api_key = api_key or os.environ.get("WORLDWEATHERONLINE_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Set WORLDWEATHERONLINE_API_KEY before fetching historical weather."
        )

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    for month in range(1, 13):
        start_date = f"{year}-{month:02}-01"
        end_date = f"{year}-{month:02}-{calendar.monthrange(year, month)[1]}"
        params = {
            "key": api_key,
            "date": start_date,
            "enddate": end_date,
            "q": "Nottingham,united+kingdom",
            "extra": "utcDateTime",
            "format": "json",
            "tp": "1",
            "includelocation": "yes",
        }

        response = httpx.get(BASE_URL, params=params)
        response.raise_for_status()
        (DATA_DIR / f"{year}_{month:02}.txt").write_bytes(response.content)


if __name__ == "__main__":
    fetch_history(2009)
