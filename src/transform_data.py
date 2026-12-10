import json
from datetime import datetime
from pathlib import Path

import pandas as pd
from tqdm import tqdm

data_dir = Path(__file__).resolve().parent.parent / "data"
temperature_data = pd.DataFrame(columns=["timestamp", "temperature"])
row_index = 0
for year in tqdm(range(2009, 2025)):
    for month in range(1, 13):
        start_date = f"{year}-{month:02}-01"
        date_split = start_date.split("-")
        with (data_dir / f"{date_split[0]}_{date_split[1]}.txt").open("r") as data_file:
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

temperature_data.sort_values("timestamp")
temperature_data.to_csv(data_dir / "nottingham_temperatures.csv")
