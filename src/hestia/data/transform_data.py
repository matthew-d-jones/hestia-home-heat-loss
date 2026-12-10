import json
from datetime import datetime
from pathlib import Path

import pandas as pd
from tqdm import tqdm

DATA_DIR = Path(__file__).resolve().parents[3] / "data"


def transform_history(first_year: int = 2009, last_year: int = 2025) -> None:
    temperature_data = pd.DataFrame(columns=["timestamp", "temperature"])
    row_index = 0
    for year in tqdm(range(first_year, last_year)):
        for month in range(1, 13):
            data_path = DATA_DIR / f"{year}_{month:02}.txt"
            with data_path.open("r") as data_file:
                loaded_data = json.load(data_file)
                for daily_data in loaded_data["data"]["weather"]:
                    for hourly_data in daily_data["hourly"]:
                        split_date = hourly_data["UTCdate"].split("-")
                        temperature_data.loc[row_index] = [
                            datetime(
                                year=int(split_date[0]),
                                month=int(split_date[1]),
                                day=int(split_date[2]),
                                hour=int(int(hourly_data["UTCtime"]) / 100),
                            ),
                            hourly_data["tempC"],
                        ]
                        row_index += 1

    temperature_data = temperature_data.sort_values("timestamp")
    temperature_data.to_csv(DATA_DIR / "nottingham_temperatures.csv")


if __name__ == "__main__":
    transform_history()
