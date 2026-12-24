import csv
from pathlib import Path
import os
from tempfile import NamedTemporaryFile
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)


def session():
    s = requests.Session()
    s.mount(
        "https://",
        HTTPAdapter(
            max_retries=Retry(
                total=2, backoff_factor=1, status_forcelist=[502, 503, 504]
            )
        ),
    )
    return s


def write(path, rows, fields=None):
    path = Path(path)
    path.parent.mkdir(exist_ok=True, parents=True)
    if not rows and not fields:
        raise ValueError("无结果，不覆盖已有文件")
    with NamedTemporaryFile(
        "w", encoding="utf-8-sig", newline="", dir=path.parent, delete=False
    ) as f:
        w = csv.DictWriter(f, lineterminator="\n", fieldnames=fields or list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    os.replace(f.name, path)


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))
