"""在记录完网站计数之后，逐个下载公开附件。"""

import csv
from hashlib import sha256
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
from urllib.parse import urlsplit

import requests

FIELDS = ["名称", "链接", "文件", "字节", "状态", "说明"]


def name_for(item):
    name = re.sub(r'[\x00-\x1f/\\:*?"<>|]', "_", item["名称"]).strip(". ")
    suffix = Path(name).suffix.lower()
    if suffix not in {
        ".doc",
        ".docx",
        ".xls",
        ".xlsx",
        ".pdf",
        ".zip",
        ".rar",
        ".7z",
        ".ppt",
        ".pptx",
        ".wps",
        ".csv",
        ".ofd",
        ".txt",
    }:
        suffix = ".bin"
    prefix = sha256(item["链接"].encode()).hexdigest()[:16]
    return prefix + "_" + Path(name).stem[:55] + suffix


def download(client, url, dest):
    if urlsplit(url).scheme != "https":
        raise ValueError("跳过非 HTTPS 链接")
    with client.request(url, stream=True) as r:
        mime = r.headers.get("Content-Type", "").lower()
        if r.status_code != 200 or "html" in mime or "json" in mime:
            raise ValueError("未返回附件，可能需要登录")
        tmp = None
        try:
            with NamedTemporaryFile(dir=dest.parent, delete=False, suffix=".part") as f:
                tmp = Path(f.name)
                for chunk in r.iter_content(65536):
                    f.write(chunk)
            size = tmp.stat().st_size
            with tmp.open("rb") as f:
                head = f.read(512).lstrip(b"\xef\xbb\xbf \t\r\n").lower()
            if not size or head.startswith(
                (b"<!doctype html", b"<html", b"<script", b"<head")
            ):
                raise ValueError("空文件或登录页面")
            if (
                not r.headers.get("Content-Encoding")
                and int(r.headers.get("Content-Length", size)) != size
            ):
                raise ValueError("文件不完整")
            tmp.replace(dest)
            return size
        finally:
            if tmp is not None:
                tmp.unlink(missing_ok=True)


def batch(folder, files, client, write):
    root = folder / "附件"
    root.mkdir(parents=True, exist_ok=True)
    manifest = folder / "下载记录.csv"
    previous = {}
    if manifest.exists():
        with manifest.open(encoding="utf-8-sig", newline="") as f:
            previous = {row["链接"]: row for row in csv.DictReader(f)}
    unique = {x["链接"]: x for x in files}
    results = {}
    for url, x in unique.items():
        file = name_for(x)
        old = previous.get(url, {})
        path = root / file
        if (
            old.get("状态") == "成功"
            and old.get("文件") == file
            and path.is_file()
            and path.stat().st_size > 0
            and str(path.stat().st_size) == old["字节"]
        ):
            results[url] = old
        else:
            results[url] = dict(
                名称=x["名称"], 链接=url, 文件=file, 字节="", 状态="待下载", 说明=""
            )
    write(manifest, FIELDS, results.values())
    for i, (url, row) in enumerate(results.items(), 1):
        if row["状态"] == "成功":
            continue
        try:
            size = download(client, url, root / row["文件"])
            row.update(字节=size, 状态="成功")
        except (requests.RequestException, ValueError) as error:
            row.update(状态="失败", 说明=str(error))
        write(manifest, FIELDS, results.values())
        print(
            f"附件 [{i}/{len(results)}]",
            row["状态"],
            row["名称"],
            row["说明"],
            flush=True,
        )
    done = sum(r["状态"] == "成功" for r in results.values())
    print(
        f"不同附件链接 {len(results)} 个，已保存 {done} 个，未完成 {len(results) - done} 个"
    )
    return done
