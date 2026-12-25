"""福州大学教务处教学通知。check 仅检查本地数据。"""

import argparse
import csv
from collections import Counter
from .fzu_files import batch
from datetime import date, datetime
import json
from pathlib import Path
import re
import sys
import time
from urllib.parse import parse_qs, urljoin, urlsplit, urldefrag, unquote

import requests
from bs4 import BeautifulSoup

START = "https://jwch.fzu.edu.cn/jxtz.htm"
COUNT = urljoin(START, "/system/resource/code/news/click/clicktimes.jsp")
OUT = Path(__file__).resolve().parents[1] / "统计" / "FZU"
FIELDS = "日期 标题 详情链接 通知人 来源 正文 附件 调课摘要 正文HTML 附件数量 列表页 采集时间".split()
FILE_FIELDS = "名称 链接 编号 下载次数 计数来源".split()
BRACKET = re.compile(r"[〖【\[]([^〗】\]]{1,35})[〗】\]]")
ATTACH = re.compile(
    r"download\.jsp|/DownloadAttach|\.(?:docx?|xlsx?|pdf|zip|rar|7z|pptx?|wps|csv|ofd)(?:[?#]|$)",
    re.I,
)


def clean(text):
    return " ".join(text.replace("\u200b", "").split())


def local(link):
    url = urlsplit(link)
    return url.scheme in ("http", "https") and url.netloc.lower() in {
        "jwch.fzu.edu.cn",
        "jwch.fzu.edu.cn:443",
    }


def parse_list(html, url):
    soup = BeautifulSoup(html, "html.parser")
    rows = {}
    for a in soup.select("li a[href], tr a[href]"):
        link = urldefrag(urljoin(url, a["href"]))[0]
        if not local(link) or not re.search(
            r"/info/\d+/\d+\.htm|/content\.jsp\?", link
        ):
            continue
        line = clean(a.find_parent(["li", "tr"]).get_text(" ", strip=True))
        m = re.search(r"(\d{4})[-./年]\s*(\d{1,2})[-./月]\s*(\d{1,2})", line)
        if not m:
            continue
        day = date(*map(int, m.groups())).isoformat()
        label = clean(a.get_text(" ", strip=True))
        title = clean(a.get("title") or label)
        tag = BRACKET.search(line) or BRACKET.match(title)
        sender = clean(tag[1]) if tag else ""
        if tag and title.startswith(tag[0]):
            title = title[len(tag[0]) :].strip()
        if title:
            rows[link] = dict(
                日期=day,
                标题=title,
                详情链接=link,
                通知人=sender,
                来源="列表" if sender else "",
                列表页=url,
            )
    for a in soup.select("a[href]"):
        if re.search(
            "下[一]?页", a.get_text(strip=True) + a.get("title", "")
        ) or "next" in a.get("rel", []):
            nxt = urljoin(url, a["href"])
            if local(nxt) and re.fullmatch(
                r"/jxtz(?:/\d+)?\.html?", urlsplit(nxt).path
            ):
                return rows, nxt
    return rows, None


def attachments(soup, url):
    seen = set()
    for a in soup.select("a[href]"):
        link = urldefrag(urljoin(url, a["href"]))[0]
        if (
            urlsplit(link).scheme not in ("http", "https")
            or not ATTACH.search(link)
            or link in seen
        ):
            continue
        seen.add(link)
        box = a.find_parent(["li", "tr", "p"]) or a.parent
        single = sum(bool(ATTACH.search(x["href"])) for x in box.select("a[href]")) == 1
        block = str(box) if single else str(a)
        params = parse_qs(urlsplit(link).query)
        aid = params.get("wbfileid", [""])[0]
        script = re.search(
            r"""getClickTimes\s*\(\s*['"]?(\d+)['"]?\s*,\s*['"]?(\d+)['"]?\s*,\s*['"]wbnewsfile['"]\s*,\s*['"]([\w-]+)""",
            block,
            re.I,
        )
        marker = re.search(r"""id=['"](?:nattach|attach)[_-]?(\d+)""", block, re.I)
        if not aid:
            aid = script[1] if script else marker[1] if marker else ""
        match = (
            re.search(
                r"(?:已下载|下载次数)\s*[：:]?\s*(\d+)", box.get_text(" ", strip=True)
            )
            if single
            else None
        )
        name = clean(a.get_text(" ", strip=True) or a.get("title", "")) or unquote(
            urlsplit(link).path.rsplit("/", 1)[-1]
        )
        item = dict(
            名称=name,
            链接=link,
            编号=aid,
            下载次数=int(match[1]) if match else None,
            计数来源="正文" if match else "",
        )
        if not match and aid.isdigit() and local(link):
            item["参数"] = dict(
                wbnewsid=aid,
                owner=script[2] if script else "1744984858",
                type="wbnewsfile",
                randomid=script[3] if script else "nattach",
            )
        yield item


def detail(html, url, get):
    soup = BeautifulSoup(html, "html.parser")
    node = soup.select_one(".v_news_content, .v_news_content_v2") or soup.select_one(
        "#vsb_content, #vsb_content_2"
    )
    if not node:
        raise ValueError("没有找到正文容器")
    files = list(attachments(soup, url))
    for el in node.select("style,script"):
        el.decompose()
    text = "\n".join(
        clean(line)
        for line in node.get_text("\n", strip=True).splitlines()
        if clean(line)
    )
    if not text:
        raise ValueError("正文为空，可能是纯图片通知")
    for item in files:
        params = item.pop("参数", None)
        if not params:
            continue
        try:
            result = json.loads(get(COUNT, params))
            number = result.get("wbshowtimes") if isinstance(result, dict) else None
            if not str(number).isdigit():
                raise ValueError("无有效 wbshowtimes")
            item.update(下载次数=int(number), 计数来源="计数接口")
        except (ValueError, requests.RequestException) as error:
            print("计数待核实", item["名称"], error)
    return dict(
        正文=text,
        正文HTML=str(node),
        附件=json.dumps(files, ensure_ascii=False),
        附件数量=len(files),
        调课摘要="",
        采集时间=datetime.now().astimezone().isoformat(timespec="seconds"),
    )


def read(path):
    if not path.exists():
        return {}
    # 带有长表格的正文 HTML 可能超过 csv 默认的单字段上限。
    previous = csv.field_size_limit()
    try:
        csv.field_size_limit(max(previous, 16 * 1024 * 1024))
        with path.open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
    except csv.Error as error:
        raise ValueError(f"无法读取 {path.name}，已保留原文件。{error}") from error
    finally:
        csv.field_size_limit(previous)
    items = {r["详情链接"]: r for r in rows}
    if len(items) != len(rows):
        raise ValueError(f"{path.name} 有重复链接，请核对原文件")
    return items


def write(path, fields, rows):
    temp = path.with_suffix(".tmp")
    with temp.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    temp.replace(path)


def inspect(rows):
    files, issues = [], []
    for row in rows.values():
        ref = {k: row[k] for k in ("日期", "标题", "详情链接", "通知人")}
        missing = [
            k
            for k in ("日期", "标题", "通知人", "正文", "正文HTML")
            if not row[k].strip()
        ]
        items = json.loads(row["附件"])
        if len(items) != int(row["附件数量"]):
            missing.append("附件数量不一致")
        for item in items:
            files.append({**ref, **item})
            if item["下载次数"] is None:
                missing.append("无下载次数 " + item["名称"])
        if missing:
            issues.append({**ref, "问题": "、".join(missing)})
    return files, issues


def save(folder, rows, errors):
    folder.mkdir(exist_ok=True, parents=True)
    files, issues = inspect(rows)
    base = ["日期", "标题", "详情链接", "通知人"]
    write(folder / "教学通知.csv", FIELDS, rows.values())
    write(folder / "附件明细.csv", base + FILE_FIELDS, files)
    write(folder / "待核对.csv", base + ["问题"], issues)
    write(
        folder / "失败记录.csv",
        list("日期 标题 详情链接 通知人 来源 列表页 错误".split()),
        errors.values(),
    )


def report(rows, errors):
    files, issues = inspect(rows)
    print("登录限制", sum("sso.fzu.edu.cn" in x["错误"] for x in errors.values()), "条")
    if rows:
        days = [x["日期"] for x in rows.values() if x["日期"]]
        if days:
            print("日期范围", min(days), "至", max(days))
        print(
            "相同正文的额外记录",
            len(rows) - len(set(x["正文"] for x in rows.values())),
            "条，未删除",
        )
        print("计数来源", dict(Counter(x["计数来源"] or "未知" for x in files)))
    print(
        f"有正文 {len(rows)} 条，字段齐全 {len(rows) - len(issues)} 条，待核对 {len(issues)} 条，失败 {len(errors)} 条"
    )
    print(
        f"附件 {len(files)} 个，下载次数缺失 {sum(f['下载次数'] is None for f in files)} 个"
    )
    for r in list(rows.values())[:3]:
        print(r["日期"], r["通知人"] or "部门待核对", r["标题"], len(r["正文"]), "字")
    return len(rows) - len(issues)


class Client:
    def __init__(self, delay):
        self.session = requests.Session()
        self.delay = delay
        self.last = 0

    def request(self, url, params=None, stream=False):
        self.final_url = url
        visited = set()
        for hop in range(6):
            if not local(url):
                raise ValueError(f"跳过站外跳转 {urlsplit(url).hostname}")
            if url in visited:
                raise ValueError("站内循环跳转")
            visited.add(url)
            time.sleep(max(0, self.delay - (time.monotonic() - self.last)))
            self.last = time.monotonic()
            r = self.session.get(
                url,
                params=params,
                timeout=(8, 25),
                allow_redirects=False,
                stream=stream,
            )
            if r.status_code in (403, 429):
                if stream:
                    r.close()
                raise RuntimeError(f"网站限制访问 HTTP {r.status_code}，请稍后再试")
            if not r.is_redirect:
                try:
                    r.raise_for_status()
                except requests.HTTPError:
                    if stream:
                        r.close()
                    raise
                self.final_url = url
                return r
            if stream:
                r.close()
            dest = urldefrag(urljoin(url, r.headers["Location"]))[0]
            if not local(dest):
                raise ValueError(f"跳过站外跳转 {urlsplit(dest).hostname}")
            if hop == 5:
                raise ValueError("站内跳转超过 5 次")
            if urlsplit(dest).scheme == "http":
                dest = "https:" + dest[5:]
            print(f"站内跳转 HTTP {r.status_code} → {urlsplit(dest).path}")
            url, params = dest, None

    def __call__(self, url, params=None):
        r = self.request(url, params)
        try:
            return r.content.decode("utf-8-sig")
        except UnicodeDecodeError:
            return r.content.decode("gb18030")


def collect(folder, get, target=520, retry=False, minimum=0):
    rows = read(folder / "教学通知.csv")
    errors = read(folder / "失败记录.csv")
    seen = set()
    failures = 0
    changed = False

    def enough():
        return len(rows) >= target and (
            not minimum or len(rows) - len(inspect(rows)[1]) >= minimum
        )

    def fetch(meta):
        nonlocal failures, changed
        link = meta["详情链接"]
        try:
            html = get(link)
            new = detail(html, get.final_url if isinstance(get, Client) else link, get)
            if link in rows:
                old = {x["链接"]: x for x in json.loads(rows[link]["附件"])}
                items = json.loads(new["附件"])
                for item in items:
                    prev = old.get(item["链接"])
                    if (
                        item["下载次数"] is None
                        and prev
                        and prev["下载次数"] is not None
                    ):
                        item.update(下载次数=prev["下载次数"], 计数来源="上次采集")
                new["附件"] = json.dumps(items, ensure_ascii=False)
            rows[link] = {**meta, **new}
            errors.pop(link, None)
            failures = 0
            print(
                f"[{len(rows)}] {meta['通知人'] or '待核对'} {meta['标题']}  附件 {new['附件数量']}",
                flush=True,
            )
        except (requests.RequestException, ValueError) as exc:
            failures = 0 if "sso.fzu.edu.cn" in str(exc) else failures + 1
            print("读取失败", link, exc)
            if link not in rows:
                errors[link] = {**meta, "错误": str(exc)}
        changed = True
        if failures >= 5:
            raise RuntimeError("连续五条读取失败，暂停采集")
        if (len(rows) + len(errors)) % 10 == 0:
            save(folder, rows, errors)

    try:
        if retry:
            for item in list(errors.values()) + inspect(rows)[1]:
                link = item["详情链接"]
                meta = rows.get(link) or errors[link]
                meta = {
                    k: meta[k]
                    for k in ("日期", "标题", "详情链接", "通知人", "来源", "列表页")
                }
                if not meta["通知人"]:
                    page = meta["列表页"]
                    html = get(page)
                    fresh, _ = parse_list(
                        html, get.final_url if isinstance(get, Client) else page
                    )
                    meta = fresh.get(link, meta)
                fetch(meta)
        else:
            page = START
            while not enough() and page and page not in seen and len(seen) < 80:
                seen.add(page)
                print("列表", page, flush=True)
                html = get(page)
                batch, page = parse_list(
                    html, get.final_url if isinstance(get, Client) else page
                )
                if not batch:
                    raise ValueError("列表未识别，检查是否能正常打开教学通知页")
                for link, meta in batch.items():
                    if enough():
                        break
                    if link not in rows and link not in errors:
                        fetch(meta)
            if not enough():
                raise RuntimeError("分页结束或达到页数上限，尚未达到正文目标")
    finally:
        if changed:
            save(folder, rows, errors)
        report(rows, errors)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action", choices=["collect", "retry", "check", "all", "attachments"]
    )
    parser.add_argument("--limit", type=int, default=520, help="累计正文目标，默认 520")
    parser.add_argument(
        "--delay", type=float, default=1.2, help="请求间隔秒数，最短 1 秒"
    )
    args = parser.parse_args()
    if args.limit < 1 or not 1 <= args.delay <= 120:
        parser.error("请检查目标条数与请求间隔")
    print("统计目录", OUT)
    if args.action == "check":
        valid = report(read(OUT / "教学通知.csv"), read(OUT / "失败记录.csv"))
        print(f"距离 500 条字段齐全的记录还差 {max(0, 500 - valid)} 条")
        return
    client = Client(args.delay)
    try:
        if args.action != "attachments":
            collect(
                OUT,
                client,
                args.limit,
                args.action == "retry",
                minimum=500 if args.action == "all" else 0,
            )
        if args.action in ("all", "attachments"):
            rows = read(OUT / "教学通知.csv")
            if not rows:
                raise ValueError("尚未采集通知")
            batch(OUT, inspect(rows)[0], client, write)
    finally:
        client.session.close()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit("已暂停，再次运行原命令即可继续。")
    except (ValueError, requests.RequestException, RuntimeError, OSError) as error:
        sys.exit(f"停止：{error}")
