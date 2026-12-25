"""按项目编号读取公开列表的申请书列。仅保存通过格式检查的文件。"""

import re
import time
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright, Error
from .common import read, write

OUT = Path(__file__).resolve().parents[1] / "统计/开源之夏"
FOLDER = OUT / "申请书"
SITE = "https://summer.ospp.ac.cn"
CODE = re.compile(r"26[A-Za-z0-9]{7}")


def address(n):
    return SITE + f"/org/projectlist?lang=zh&pageNum={n}&pageSize=50"


def valid(data):
    return (
        data.startswith(b"%PDF-")
        and b"%%EOF" in data[-2048:]
        and b"startxref" in data[-2048:]
    )


def codes(text, known):
    return list(
        dict.fromkeys(
            k
            for k in re.findall(
                r"(?<![a-zA-Z0-9])26[A-Za-z0-9]{7}(?![a-zA-Z0-9])", text
            )
            if k in known
        )
    )


def save(folder, code, data):
    if not CODE.fullmatch(code) or not valid(data):
        raise ValueError("编号或 PDF 格式不正确")
    path = folder / (code + ".pdf")
    temp = path.with_suffix(".part")
    temp.write_bytes(data)
    temp.replace(path)


def load(tab, n, known, seen):
    r = tab.goto(address(n), wait_until="domcontentloaded", timeout=45000)
    if r and r.status >= 400:
        raise ValueError(f"列表 HTTP {r.status}")
    for _ in range(40):
        tab.wait_for_timeout(500)
        text = tab.locator("body").inner_text()
        ids = codes(text, known)
        if "申请书" in text and ids and not seen.intersection(ids):
            tab.wait_for_timeout(800)
            ids = codes(tab.locator("body").inner_text(), known)
            if ids and not seen.intersection(ids):
                print(f"列表第 {n} 页，识别到 {len(ids)} 个项目", flush=True)
                return ids
    raise ValueError("页面未就绪或翻页重复，已保留进度")


def locate(tab, code, known):
    # 兼容普通表格、组件表格和 div 模拟的项目行。
    for label in tab.get_by_text(code, exact=True).all():
        if not label.is_visible():
            continue
        row = label.locator("xpath=ancestor::*[.//*[normalize-space(.)='查看']][1]")
        if not row.count() or codes(row.inner_text(), known) != [code]:
            continue
        choices = [
            c for c in row.get_by_text("查看", exact=True).all() if c.is_visible()
        ]
        if len(choices) == 1:
            return choices[0]
    return None


def capture(ctx, tab, button):
    downloads = []
    responses = []
    pages = [tab]
    downloaded = downloads.append
    handled = set()

    def hook(page):
        pages.append(page)
        page.on("download", downloaded)

    def watch(r):
        if (
            r.request.resource_type in ("document", "xhr", "fetch", "other")
            or ".pdf" in urlsplit(r.url).path.lower()
        ):
            responses.append(r)

    tab.on("download", downloaded)
    ctx.on("page", hook)
    ctx.on("response", watch)
    initial = tab.url
    events = []
    try:
        button.click(timeout=8000, no_wait_after=True)
        for _ in range(60):
            tab.wait_for_timeout(250)
            while downloads:
                d = downloads.pop()
                path = d.path()
                if path:
                    data = path.read_bytes()
                    if valid(data):
                        return data, "文件下载"
            while responses:
                r = responses.pop(0)
                kind = r.headers.get("content-type", "").split(";")[0]
                events.append(f"{r.status} {kind[:40]}")
                if r.status in (401, 403, 429):
                    raise ValueError(f"访问受限 HTTP {r.status}，已停止")
                if r.status != 200:
                    continue
                if (
                    "pdf" in kind
                    or "octet-stream" in kind
                    or ".pdf" in urlsplit(r.url).path.lower()
                    or "attachment" in r.headers.get("content-disposition", "")
                ):
                    try:
                        data = r.body()
                    except Error:
                        data = b""
                    if valid(data):
                        return data, "网页响应"
                    # Chrome 的 PDF 查看器可能只给出预览外壳。仅重读刚刚实际返回 PDF 的公开 GET 地址。
                    if (
                        r.request.method == "GET"
                        and r.url.startswith("https://")
                        and "pdf" in kind
                        and r.url not in handled
                    ):
                        handled.add(r.url)
                        file = ctx.request.get(r.url, timeout=25000, max_redirects=0)
                        try:
                            if file.status in (401, 403, 429):
                                raise ValueError(f"访问受限 HTTP {file.status}，已停止")
                            if file.status == 200:
                                data = file.body()
                                if valid(data):
                                    return data, "公开 PDF 预览"
                        finally:
                            file.dispose()
            if _ in (6, 22, 45):
                for page in pages.copy():
                    if page.is_closed():
                        continue
                    for node in page.locator(
                        "iframe[src],embed[src],object[data]"
                    ).all():
                        url = (
                            node.get_attribute("src", timeout=1000)
                            or node.get_attribute("data", timeout=1000)
                            or ""
                        )
                        if url.startswith("blob:"):
                            import base64

                            value = node.evaluate(
                                """async (el,url)=>{const b=await (await fetch(url)).blob();return new Promise(resolve=>{const f=new FileReader();f.onload=()=>resolve(f.result.split(',')[1]);f.readAsDataURL(b)})}""",
                                url,
                            )
                            data = base64.b64decode(value)
                            if valid(data):
                                return data, "页面预览"
        print(
            "观察到的响应类型",
            list(dict.fromkeys(events))[:12],
            "新窗口",
            len(pages) - 1,
        )
        return None, "未识别到完整 PDF"
    finally:
        ctx.remove_listener("response", watch)
        ctx.remove_listener("page", hook)
        tab.remove_listener("download", downloaded)
        for page in pages[1:]:
            if not page.is_closed():
                page.close()
        if not tab.is_closed() and tab.url == initial:
            tab.keyboard.press("Escape")


def existing(folder, known):
    return {
        p.stem
        for p in folder.glob("*.pdf")
        if p.stem in known and valid(p.read_bytes())
    }


def run():
    known = {
        r["项目编号"] for r in read(OUT / "项目.csv") if CODE.fullmatch(r["项目编号"])
    }
    if not known:
        raise ValueError("缺少项目编号")
    FOLDER.mkdir(exist_ok=True)
    ignore = FOLDER / ".gitignore"
    if not ignore.exists():
        ignore.write_text("*\n", encoding="utf-8")
    done = existing(FOLDER, known)
    print("本地已通过 PDF 格式检查", len(done), "/", len(known))
    if done == known:
        return
    from hashlib import sha256

    hashes = {sha256((FOLDER / (c + ".pdf")).read_bytes()).digest(): c for c in done}
    seen = set()
    tested = False
    manifest = FOLDER / "下载记录.csv"
    records = {r["项目编号"]: r for r in read(manifest)} if manifest.exists() else {}
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=False)
        ctx = browser.new_context(accept_downloads=True)
        tab = ctx.new_page()
        n = 0
        failures = 0
        while seen != known:
            n += 1
            ids = load(tab, n, known, seen)
            for code in ids:
                if code in done:
                    continue
                button = locate(tab, code, known)
                if not button and tested:
                    load(tab, n, known, seen)
                    button = locate(tab, code, known)
                data = None
                status = "未找到本行唯一的查看入口"
                if button:
                    print("检查申请书", code, flush=True)
                    try:
                        data, status = capture(ctx, tab, button)
                    except Error as exc:
                        status = "浏览器读取失败 " + type(exc).__name__
                if data:
                    digest = sha256(data).digest()
                    if digest in hashes:
                        raise ValueError(
                            f"{code} 与 {hashes[digest]} 文件完全相同，暂停核对"
                        )
                    save(FOLDER, code, data)
                    hashes[digest] = code
                    done.add(code)
                    failures = 0
                else:
                    failures += 1
                records[code] = {
                    "项目编号": code,
                    "结果": status,
                    "字节数": len(data or b""),
                }
                write(manifest, list(records.values()))
                print(f"[{len(done)}/{len(known)}] {code} {status}", flush=True)
                if not tested and data:
                    tested = True
                    print("首份 PDF", FOLDER / (code + ".pdf"))
                    if input(
                        "请核对首份申请书，确认对应后按回车继续，其余输入停止："
                    ).strip():
                        return
                if failures >= 3 or (button and not tested and not data):
                    raise ValueError("请发回终端最后几行，暂不继续批量点击")
                if data and (
                    tab.url != address(n)
                    or tab.locator(
                        "[role=dialog]:visible,.el-dialog:visible,.ant-modal:visible"
                    ).count()
                ):
                    load(tab, n, known, seen)
                time.sleep(1.5)
            seen.update(ids)
        print(
            "已检查",
            len(seen),
            "个项目，PDF 格式通过",
            len(done),
            "个，未获得",
            len(known - done),
            "个",
        )


if __name__ == "__main__":
    try:
        run()
    except ValueError as exc:
        raise SystemExit("暂停：" + str(exc))
    except Error as exc:
        raise SystemExit("浏览器异常 " + type(exc).__name__ + "，已保留进度")
    except KeyboardInterrupt:
        print("已停止")
