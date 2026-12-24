"""一次请求，同时取得两个时间粒度的数据。"""

from datetime import datetime, timedelta
import csv
import requests
from .common import DATA, write

H = "temperature_2m relative_humidity_2m apparent_temperature precipitation weather_code cloud_cover wind_speed_10m wind_direction_10m shortwave_radiation_instant is_day".split()
D = "temperature_2m_mean temperature_2m_max temperature_2m_min precipitation_sum sunshine_duration".split()


def split_legacy(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rd = csv.reader(f)
        if next(rd) != ["time", *H, "time", *D]:
            raise ValueError("旧表字段不匹配")
        hours, days = [], {}
        for row in rd:
            if len(row) != 16:
                raise ValueError("旧表应有 16 个值")
            hours.append(dict(zip(["time", *H], row[:11], strict=True)))
            day = row[0][:10]
            record = dict(zip(["time", *D], [day, *row[11:]], strict=True))
            if days.setdefault(day, record) != record:
                raise ValueError(day + " 日值不一致")
    return hours, list(days.values())


def validate(hours, days):
    for rows, n, step, fmt, keys in [
        (hours, 8784, 1, "%Y-%m-%dT%H:%M", H),
        (days, 366, 24, "%Y-%m-%d", D),
    ]:
        if len(rows) != n:
            raise ValueError(f"记录数量不符 {len(rows)}")
        for i, row in enumerate(rows):
            expected = (datetime(2024, 1, 1) + timedelta(hours=i * step)).strftime(fmt)
            if row["time"] != expected or any(row[k] in (None, "") for k in keys):
                raise ValueError(expected + " 时间或数值异常")
    for r in days:
        if not float(r[D[2]]) <= float(r[D[0]]) <= float(r[D[1]]):
            raise ValueError(r["time"])


def save(hours, days):
    validate(hours, days)
    write(
        DATA / "weather_hourly.csv",
        [
            {
                ("cloud_cover_total" if k == "cloud_cover" else k): v
                for k, v in r.items()
            }
            for r in hours
        ],
    )
    write(DATA / "weather_daily.csv", days)


def fetch():
    params = dict(
        latitude=26.05942,
        longitude=119.198,
        timezone="Asia/Shanghai",
        start_date="2024-01-01",
        end_date="2024-12-31",
        models="era5",
        hourly=",".join(H),
        daily=",".join(D),
    )
    response = requests.get(
        "https://archive-api.open-meteo.com/v1/archive",
        params=params,
        timeout=90,
        allow_redirects=False,
    )
    response.raise_for_status()
    data = response.json()

    def unpack(group, fields):
        names = ["time", *fields]
        return [
            dict(zip(names, row, strict=True))
            for row in zip(*(data[group][k] for k in names), strict=True)
        ]

    save(unpack("hourly", H), unpack("daily", D))


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser()
    p.add_argument("--legacy")
    a = p.parse_args()
    if a.legacy:
        save(*split_legacy(a.legacy))
    else:
        fetch()
