"""开源之夏经典模式。浏览器定位接口，requests 分页读取公开数据。"""

import argparse
from contextlib import ExitStack
import json
import re
import time
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit, urljoin

from bs4 import BeautifulSoup
import requests

from .common import read, write

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "统计/开源之夏"
SITE = "https://summer.ospp.ac.cn"
LIST = SITE + "/org/projectlist"
FIELDS = {
    "项目编号": "projectCode programCode proCode projectNo programNo proNo projectNum programNum proNum projectId programId proId id",
    "项目名": "programName projectName proName programTitle projectTitle title name",
    "项目难度": "difficulty proLevel projectLevel difficultyName level",
    "技术标签": "techTag techTags technologyTags proTec technology technicalField tags technicalTag",
    "项目简述": "programBrief programIntro programSummary projectDescription programDescription projectDesc programDesc proDesc projectIntro projectBrief proBrief brief description summary intro",
    "产出要求": "programOutputRequirement programOutputRequirements programRequirements programOutputRequire outputRequirements outputRequirement projectOutput programOutput projectRequirement projectRequirements proReq proOutput proRequirement expectedResults outputRequire output requirement requirements expectedOutput deliverables",
    "申请书链接": "proposalUrl proposalPdf projectProposalUrl applicationUrl proposal",
}
REQUIRED = list(FIELDS)[:6]
PAGE = "pageNum pageNo current pageIndex page currentPage pageNumber".split()


def pick(obj, keys):
    lookup = {k.lower().replace("_", ""): v for k, v in obj.items()}
    for key in keys.split():
        v = lookup.get(key.lower())
        if v is not None and v != "" and v != []:
            return v
    return ""


def plain(value):
    if isinstance(value, list):
        return "、".join(filter(None, (plain(v) for v in value)))
    if isinstance(value, dict):
        return plain(pick(value, "name label value text url"))
    s = str(value or "").strip()
    if s.startswith("["):
        try:
            return plain(json.loads(s))
        except ValueError:
            pass
    if re.search(r"</?\w+[^>]*>", s):
        s = BeautifulSoup(s, "html.parser").get_text(" ", strip=True)
    return s


def project_id(item):
    for name in FIELDS["项目编号"].split() + [
        k for k in item if re.search(r"(number|serial|code|no|num)$", k, re.I)
    ]:
        code = str(pick(item, name))
        if re.fullmatch("26[a-zA-Z0-9]{7}", code):
            return code
    return ""


def link(code):
    return SITE + f"/org/prodetail/{code}?lang=zh&list=pro"


def record(item, detail):
    code = project_id(item)
    if project_id(detail) and project_id(detail) != code:
        raise ValueError("详情编号不匹配 " + code)
    row = {k: plain(pick(detail, v) or pick(item, v)) for k, v in FIELDS.items()}
    row["项目编号"] = code
    row["详情链接"] = link(code)
    url = row["申请书链接"]
    row["申请书链接"] = urljoin(SITE, url) if url.startswith(("https://", "/")) else ""
    return row


def objects(data):
    if isinstance(data, dict):
        yield data
        for v in data.values():
            yield from objects(v)


def listing(data):
    total = None
    for obj in objects(data):
        n = pick(obj, "total totalCount totalElements totalSize recordsTotal")
        if str(n).isdigit():
            total = int(n)
        for rows in obj.values():
            if (
                isinstance(rows, list)
                and rows
                and isinstance(rows[0], dict)
                and project_id(rows[0])
            ):
                return rows, total
    return [], None


def detail_of(data, code):
    options = [o for o in objects(data) if project_id(o) in ("", code)]

    def score(o):
        return sum(bool(pick(o, k)) for k in FIELDS.values())

    return max(options, key=score, default={})


def trusted(url):
    u = urlsplit(url)
    return (
        u.scheme == "https"
        and (u.hostname or "").endswith((".ospp.ac.cn", ".summer-ospp.ac.cn"))
        or (u.scheme == "https" and u.hostname == "summer-ospp.ac.cn")
    )


def template(req):
    u = urlsplit(req.url)
    query = dict(parse_qsl(u.query, keep_blank_values=True))
    body = req.post_data_json if req.post_data else {}
    if not isinstance(body, dict) or re.search(
        "token|password|cookie|authorization|secret|signature|sessionid",
        json.dumps([query, body]),
        re.I,
    ):
        raise ValueError("跳过含身份信息或格式未知的请求")
    return (
        req.method,
        u._replace(query="", fragment="").geturl(),
        query,
        body,
        "application/json" in req.headers.get("content-type", ""),
    )


def replace(value, old, new):
    if isinstance(value, dict):
        return {k: replace(v, old, new) for k, v in value.items()}
    if str(value) == old:
        return int(new) if isinstance(value, int) else new
    return value


def fetch(s, t, page=None, swap=None):
    method, url, q, b, is_json = t
    q, b = q.copy(), b.copy()
    if page is not None:
        for obj in (q, b):
            key = next((k for k in PAGE if k in obj), None)
            if key:
                obj[key] = str(page) if isinstance(obj[key], str) else page
                break
        else:
            raise ValueError("未找到页码参数，请核对列表参数名")
    if swap:
        old, new = swap
        url = url.replace("/" + old, "/" + new)
        q, b = replace(q, old, new), replace(b, old, new)
    time.sleep(1)
    r = s.request(
        method,
        url,
        params=q,
        timeout=(10, 30),
        allow_redirects=False,
        **({"json" if is_json else "data": b} if b else {}),
    )
    if r.status_code != 200 or not r.content.lstrip().startswith((b"{", b"[")):
        raise ValueError(f"接口响应 HTTP {r.status_code}，未得到项目 JSON，停止")
    return r.json()


class PageIncomplete(ValueError):
    """单个项目未能可靠读取，可以暂存编号后继续。"""


def page_fields(text, code):
    if not text.strip():
        raise PageIncomplete("详情页正文为空")
    if not re.search(r"(?<![a-zA-Z0-9])" + re.escape(code) + r"(?![a-zA-Z0-9])", text):
        raise PageIncomplete("详情页未显示对应编号 " + code)

    def section(begin, end):
        match = re.search(
            r"(?:^|\n)[ \t]*(?:"
            + begin
            + r")[ \t：:]*\s*(.*?)(?=\n[ \t]*(?:"
            + end
            + r")(?:[ \t：:]|\n|$))",
            text,
            re.S,
        )
        return " ".join(match[1].split()) if match else ""

    return {
        "techTag": section("技术领域|技术标签", "编程语言|项目简述"),
        "proDesc": section("项目简述|项目简介", "项目产出要求|产出要求"),
        "proReq": section(
            "项目产出要求|产出要求", "项目技术要求|技术要求|项目导师|相关资料|项目仓库"
        ),
    }


def read_page(tab, code):
    from playwright.sync_api import TimeoutError as BrowserTimeout

    for attempt in range(3):
        try:
            return read_once(tab, code)
        except (PageIncomplete, BrowserTimeout) as exc:
            reason = str(exc) if isinstance(exc, PageIncomplete) else "浏览器等待超时"
            if attempt == 2:
                raise PageIncomplete(reason) from exc
            delay = 3 * (attempt + 1)
            print(code, reason, f"{delay} 秒后重试 {attempt + 1}/2", flush=True)
            time.sleep(delay)


def read_once(tab, code):
    from playwright.sync_api import TimeoutError as BrowserTimeout

    response = tab.goto(link(code), wait_until="domcontentloaded", timeout=45000)
    if response and response.status in (502, 503, 504):
        raise PageIncomplete(f"详情页暂不可用 HTTP {response.status}")
    if response and response.status >= 400:
        raise ValueError(f"详情页面 HTTP {response.status}，停止")
    try:
        tab.wait_for_function(
            """code => {
          const text=document.body?.innerText || '';
          return text.includes(code) && text.includes('产出要求') &&
                 /技术要求|项目导师|相关资料|项目仓库/.test(text);
        }""",
            arg=code,
            timeout=20000,
        )
    except BrowserTimeout:
        print("未等到完整详情，页面路径", urlsplit(tab.url).path[:85])
    text = tab.locator("body").inner_text()
    print(
        code,
        "页面字数",
        len(text),
        "识别到的栏目",
        [
            h
            for h in ("技术领域", "项目简述", "项目简介", "产出要求", "技术要求")
            if h in text
        ],
    )
    fields = page_fields(text, code)
    for a in tab.locator("a[href]").all():
        if "申请书" in a.inner_text():
            url = urljoin(tab.url, a.get_attribute("href") or "")
            if (
                trusted(url)
                and urlsplit(url).path.lower().endswith(".pdf")
                and not urlsplit(url).query
            ):
                fields["proposalUrl"] = url
                break
    return fields


def supplement(row, fields):
    for name in ("技术标签", "项目简述", "产出要求", "申请书链接"):
        if not row[name]:
            row[name] = plain(pick(fields, FIELDS[name]))
    return row


def discover(known, stack):
    from playwright.sync_api import sync_playwright

    found = []

    def watch(r):
        req = r.request
        if (
            req.resource_type in ("xhr", "fetch")
            and req.method in ("GET", "POST")
            and trusted(r.url)
            and r.status == 200
        ):
            found.append(r)

    def samples():
        for r in found.copy():
            try:
                data = r.json()
                t = template(r.request)
            except Exception as exc:
                print(
                    "未解析响应",
                    urlsplit(r.url).path[:85],
                    r.status,
                    type(exc).__name__,
                )
                continue
            print(
                t[0],
                urlsplit(t[1]).path[:90],
                "参数名",
                list(t[2]) + list(t[3]),
                "返回字段",
                list(data)[:12] if isinstance(data, dict) else "数组",
            )
            yield t, data

    p = stack.enter_context(sync_playwright())
    browser = p.chromium.launch(channel="chrome", headless=False)
    stack.callback(browser.close)
    tab = browser.new_page()
    tab.on("response", watch)

    def visit(url):
        found.clear()
        r = tab.goto(url, wait_until="domcontentloaded", timeout=45000)
        if r and r.status >= 400:
            raise ValueError(f"页面返回 HTTP {r.status}，停止")
        tab.wait_for_timeout(4500)

    print("正在打开开源之夏项目列表，请等待终端提示…", flush=True)
    visit(LIST)
    input(
        "请确认 Chrome 中是 2026 年经典模式项目列表，保持第 1 页、无筛选。看到项目后按回车，退出按 Ctrl+C。"
    )
    tab.wait_for_timeout(500)
    choices = []
    for t, d in samples():
        rows, total = listing(d)
        if rows:
            choices.append((t, rows, total))
    if not choices:
        raise ValueError("没有识别到 2026 项目列表，请发回上方接口字段名")
    lt, rows, total = choices[-1]
    print("列表字段", list(rows[0]), "总数", total)
    first = next((x for x in rows if project_id(x) in known), rows[0])
    code = project_id(first)
    print("正在定位项目详情接口", code, flush=True)
    found.clear()
    cache = {}
    try:
        cache[code] = read_page(tab, code)
    except PageIncomplete as exc:
        print("页面诊断", exc)
    tab.remove_listener("response", watch)

    def fallback(current):
        if current not in cache:
            time.sleep(1)
            cache[current] = read_page(tab, current)
        return cache[current]

    candidates = []
    for t, d in samples():
        item = detail_of(d, code)
        print("候选详情字段", list(item)[:65])
        if not item or not re.search("detail|project|program|/pro|/getpro", t[1], re.I):
            continue
        for ident in [code] + [
            str(first[k])
            for k in first
            if k.lower() in ("proid", "programid", "projectid", "id")
            and str(first[k]).isdigit()
            and len(str(first[k])) >= 3
        ]:
            if (
                "/" + ident in t[1]
                or ident in map(str, [*t[2].values(), *t[3].values()])
            ) and (
                project_id(item) == code
                or pick(item, FIELDS["项目简述"])
                or pick(item, FIELDS["产出要求"])
            ):
                key = next((k for k, v in first.items() if str(v) == ident), None)
                if key:
                    candidates.append(
                        (
                            sum(bool(pick(item, v)) for v in FIELDS.values()),
                            t,
                            key,
                            ident,
                        )
                    )
                break
    if not candidates:
        print("列表使用 requests 分页，详情改用浏览器读取公开正文。")

        return lt, None, "programCode", code, fallback
    _, dt, key, ident = max(candidates, key=lambda c: c[0])
    return lt, dt, key, ident, fallback


def missing(row):
    return [k for k in REQUIRED if not row.get(k, "").strip()]


def report(rows, known, total):
    codes = {r["项目编号"] for r in rows}
    n = sum(not missing(r) for r in rows)
    print(
        f"接口总数 {total or '未知'}，已保存 {len(rows)}，不同编号 {len(codes)}，六项齐全 {n}，申请书链接 {sum(bool(r.get('申请书链接')) for r in rows)}"
    )
    if known:
        print(f"采集前已有 {len(known)} 个编号，本次结果新增 {len(codes - known)} 个")
    return bool(total and total == len(codes) == len(rows) == n)


def load_rows(path):
    return read(path) if path.exists() else []


def collect(trial, known):
    with ExitStack() as stack:
        run_pages(trial, known, *discover(known, stack))


def run_pages(trial, known, lt, dt, key, ident, fallback):
    path = OUT / ("试采.csv" if trial else "项目.csv")
    saved = {r["项目编号"]: r for r in load_rows(path)} if not trial else {}
    pending_file = OUT / "待补.csv"
    pending = {
        r["项目编号"]: r for r in load_rows(pending_file) if r["项目编号"] not in saved
    }

    def sync_pending():
        write(
            pending_file,
            list(pending.values()),
            fields=["项目编号", "项目名", "原因", "详情链接"],
        )

    if not trial and pending_file.exists():
        sync_pending()
    seen = set()
    total = None
    with requests.Session() as s:
        s.headers["Referer"] = LIST
        for page in range(1, 1001):
            items, count = listing(fetch(s, lt, page=page))
            if not items or not count or (total and total != count):
                raise ValueError("列表为空、总数缺失或发生变化，请检查接口")
            if total is None and not trial:
                write(OUT / "进度.csv", [{"接口总数": count}])
                print("已有", len(saved), "条，按编号跳过完整项目")
            total = count
            print("第", page, "页，本页", len(items), "条，接口总数", count, flush=True)
            for item in items:
                code = project_id(item)
                if not code or code in seen or key not in item or len(seen) >= total:
                    raise ValueError("项目编号异常或分页重复，请核对列表 " + code)
                seen.add(code)
                if code in saved and not missing(saved[code]):
                    continue
                detail = {}
                if dt is not None:
                    data = fetch(s, dt, swap=(ident, str(item[key])))
                    detail = detail_of(data, code)
                row = record(item, detail)
                row["详情来源"] = "接口"
                error = ""
                if fallback and (dt is None or missing(row)):
                    try:
                        supplement(row, fallback(code))
                    except PageIncomplete as exc:
                        error = str(exc)
                    row["详情来源"] = "公开页面" if dt is None else "接口及公开页面"
                print(
                    code,
                    row["项目名"][:55],
                    row["项目难度"],
                    row["技术标签"][:50],
                    "简述",
                    len(row["项目简述"]),
                    "字，产出",
                    len(row["产出要求"]),
                    "字，缺少",
                    missing(row) or "无",
                    flush=True,
                )
                if missing(row):
                    print("详情字段", list(detail)[:65])
                    if not trial:
                        reason = error or "缺少" + "、".join(missing(row))
                        pending[code] = {
                            "项目编号": code,
                            "项目名": row["项目名"],
                            "原因": reason,
                            "详情链接": link(code),
                        }
                        sync_pending()
                        print(code, reason, "已记入待补.csv，继续下一项", flush=True)
                        continue
                saved[code] = row
                write(path, list(saved.values()))
                if not trial and pending.pop(code, None):
                    sync_pending()
                if trial and len(seen) == min(3, total):
                    report(list(saved.values()), known, total)
                    print("试采文件", path)
                    return
            if len(seen) == total:
                break
    valid = report(list(saved.values()), known, total)
    if pending:
        print("待补", len(pending), "项，重新执行 collect 可补采", pending_file)
        return
    if seen == set(saved) and valid:
        write(OUT / "核验.csv", [{"接口总数": total, "本次唯一编号数": len(seen)}])
        print("分页与六项字段核验通过", path)
    else:
        raise ValueError("未通过全量校验，检查项目集合或字段")


def pdf():
    folder = OUT / "申请书"
    folder.mkdir(parents=True, exist_ok=True)
    n = 0
    for row in load_rows(OUT / "项目.csv"):
        url = row["申请书链接"]
        code = row["项目编号"]
        if not trusted(url) or not re.fullmatch(r"26[a-zA-Z0-9]{7}", code):
            continue
        dest = folder / (code + ".pdf")
        if dest.exists():
            continue
        time.sleep(1)
        r = requests.get(url, timeout=45, allow_redirects=False)
        if r.status_code in (403, 429):
            raise ValueError("申请书访问受限，停止")
        if (
            r.status_code == 200
            and r.content.startswith(b"%PDF-")
            and b"%%EOF" in r.content[-1024:]
        ):
            tmp = dest.with_suffix(".part")
            tmp.write_bytes(r.content)
            tmp.replace(dest)
            n += 1
    print("新增公开申请书 PDF", n)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["trial", "collect", "check", "pdf"])
    action = parser.parse_args().action
    OUT.mkdir(parents=True, exist_ok=True)
    print("保存目录", OUT)
    if action == "check":
        verified = load_rows(OUT / "进度.csv") or load_rows(OUT / "核验.csv")
        print("已尝试但待补", len(load_rows(OUT / "待补.csv")), "条")
        report(
            load_rows(OUT / "项目.csv"),
            set(),
            int(verified[0]["接口总数"]) if verified else None,
        )
    elif action == "pdf":
        pdf()
    else:
        # 首次采集没有项目表，直接从当前列表选择示例项目。
        known = {r["项目编号"] for r in load_rows(OUT / "项目.csv") if r.get("项目编号")}
        collect(action == "trial", known)


if __name__ == "__main__":
    from playwright.sync_api import Error as BrowserError

    try:
        main()
    except BrowserError as exc:
        raise SystemExit(
            "浏览器读取失败，请检查 Chrome 和页面加载情况。"
            + str(exc).splitlines()[0][:150]
        )
    except KeyboardInterrupt:
        print("已停止")
    except requests.RequestException as exc:
        raise SystemExit("网络请求失败 " + type(exc).__name__)
    except ValueError as exc:
        raise SystemExit("暂停：" + str(exc))
