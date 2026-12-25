"""从 FZU 原始 CSV 生成清洗表。只写入指定的输出目录。"""

import argparse
import csv
import json
import re
import zipfile
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1] / "统计" / "FZU"
SPACE = re.compile(r"[\s\u200b\ufeff]+")
BRACKETS = re.compile(r"[()（）]")


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, strict=True))


def write(path, rows, columns):
    temp = path.with_suffix(".tmp")
    with temp.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(
            stream, fieldnames=columns, lineterminator="\n", extrasaction="ignore"
        )
        writer.writeheader()
        writer.writerows(rows)
    temp.replace(path)


def clean(text):
    # 去掉括号本身，留下括号内的课程上下册、星期、年级等信息。
    text = re.sub(r"[\u200b\ufeff]", "", text)
    text = SPACE.sub(" ", BRACKETS.sub(" ", text)).strip()
    text = re.sub(r"(?<=[\u3400-\u9fff]) (?=[\u3400-\u9fff])", "", text)
    text = re.sub(r" (?=[，。；、：？！．％》〕】])|(?<=[《〔【]) ", "", text)
    text = re.sub(r"(?<=\d) (?=[年月日时分号%])", "", text)
    return text.strip()


def core(text):
    return SPACE.sub("", BRACKETS.sub("", text))


def body(row):
    # 不在 span 边界插空格，避免 202 和 6 被分开。段落、表格单元格之间保留分隔。
    soup = BeautifulSoup(row["正文HTML"], "html.parser")
    for el in soup.select("script,style"):
        el.decompose()
    for el in soup.select("p,li,br,td,th,div,tr,h1,h2,h3,h4,hr"):
        el.insert_after(" ")
    value = clean(soup.get_text())
    if not value or core(value) != core(row["正文"]):
        value = clean(row["正文"])
    if core(value) != core(row["正文"]):
        raise ValueError("正文字符不一致 " + row["详情链接"])
    return value


def file_type(path):
    """根据文件头及 Office 压缩包内的目录判断，不执行或解压附件。"""
    if not path.is_file():
        return "未核验"
    with path.open("rb") as f:
        sig = f.read(8)
    if sig.startswith(b"%PDF"):
        return "pdf"
    if sig.startswith(b"Rar!"):
        return "rar"
    if sig.startswith(b"PK") and zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            for part, kind in [
                ("word/document.xml", "docx"),
                ("xl/workbook.xml", "xlsx"),
                ("ppt/presentation.xml", "pptx"),
            ]:
                if part in z.NameToInfo:
                    return kind
        return "zip"
    if sig.startswith(bytes.fromhex("d0cf11e0")):
        return "OLE 复合文档"
    return "未识别"


def unique(rows, key):
    result = {r[key]: r for r in rows}
    if len(result) != len(rows) or "" in result:
        raise ValueError("键缺失或重复 " + key)
    return result


def run(src, dest):
    old = csv.field_size_limit()
    try:
        csv.field_size_limit(max(old, 16 * 1024 * 1024))
        raw = read(src / "教学通知.csv")
        links = read(src / "附件明细.csv")
        downloads = unique(read(src / "下载记录.csv"), "链接")
        failures = read(src / "失败记录.csv")
    finally:
        csv.field_size_limit(old)
    for d in downloads.values():
        d["格式"] = file_type(src / "附件" / Path(d["文件"]).name)
    notices = unique(raw, "详情链接")
    if not raw:
        raise ValueError("没有通知")
    expected = Counter(
        (
            r["详情链接"],
            a["链接"],
            a["名称"],
            str(a["下载次数"]) if a["下载次数"] is not None else "",
        )
        for r in raw
        for a in json.loads(r["附件"])
    )
    actual = Counter(
        (a["详情链接"], a["链接"], a["名称"], a["下载次数"]) for a in links
    )
    if actual != expected or {a["链接"] for a in links} != set(downloads):
        raise ValueError("通知与附件明细或下载记录不一致")
    clean_rows, files, review = [], [], []
    groups, bodies, by_url = defaultdict(list), defaultdict(list), defaultdict(list)
    for a in links:
        by_url[a["详情链接"]].append(a)

    def note(kind, r, msg):
        review.append(
            dict(
                检查项=kind,
                日期=r["日期"],
                标题=r["标题"],
                详情链接=r["详情链接"],
                处理=msg,
            )
        )

    for r in raw:
        url = r["详情链接"]
        if not r["正文"].strip() or len(by_url[url]) != int(r["附件数量"]):
            raise ValueError("正文为空或附件数不一致 " + url)
        day = date.fromisoformat(r["日期"]).isoformat()
        title = clean(r["标题"])
        sender = clean(r["通知人"])
        dept = sender if sender and sender != "教学通知" else "未明确"
        if dept == "未明确":
            note("通知人是栏目名", r, "保留列表原值，不推测实际部门")
        item = dict(
            日期=day,
            标题=title,
            通知人=sender,
            部门统计口径=dept,
            详情链接=url,
            正文=body(r),
            附件数量=len(by_url[url]),
            课程调整=int("课程调整" in title),
            采集时间=r["采集时间"],
        )
        key = (day, r["标题"], r["正文"])
        groups[key].append(item)
        bodies[r["正文"]].append(item)
        clean_rows.append(item)
        for a in by_url[url]:
            v = a["下载次数"]
            d = downloads[a["链接"]]
            if v and not v.isdecimal():
                raise ValueError("非法下载次数 " + v)
            if not v:
                note("下载次数缺失", r, a["名称"] + "，保留空值")
            files.append(
                dict(
                    日期=day,
                    标题=title,
                    通知人=sender,
                    部门统计口径=dept,
                    详情链接=url,
                    名称=clean(a["名称"]),
                    链接=a["链接"],
                    编号=a["编号"],
                    下载次数=int(v) if v else "",
                    计数来源=a["计数来源"] or "未知",
                    下载状态=d["状态"],
                    本地文件=d["文件"],
                    字节=d["字节"],
                    文件格式=d["格式"],
                )
            )
    events = []
    for items in groups.values():
        first = next((x for x in items if x["部门统计口径"] != "未明确"), items[0])
        event = first["详情链接"]
        for x in items:
            x["事件主链接"] = event
            x["同事件发布数"] = len(items)
        events.append(
            dict(
                日期=first["日期"],
                标题=first["标题"],
                正文=first["正文"],
                主链接=event,
                发布数=len(items),
                发布栏目=" | ".join(x["通知人"] for x in items),
                全部链接=" | ".join(x["详情链接"] for x in items),
            )
        )
    for items in bodies.values():
        if len(items) > 1:
            for x in items:
                note(
                    "正文相同",
                    x,
                    "同日同题，仅事件表合并"
                    if x["同事件发布数"] > 1
                    else "标题或日期不同，单独保留",
                )
    counts = Counter(a["链接"] for a in files)
    for a in files:
        a["链接出现次数"] = counts[a["链接"]]
        if counts[a["链接"]] > 1:
            note("附件链接复用", a, a["名称"] + "，保留通知关联")
    by_file = defaultdict(list)
    for a in files:
        by_file[a["链接"]].append(a)
    unique_files = []
    for url, d in downloads.items():
        same = by_file[url]
        a = same[0]
        unique_files.append(
            dict(
                名称=a["名称"],
                链接=url,
                关联记录数=len(same),
                下载次数=a["下载次数"]
                if len({x["下载次数"] for x in same}) == 1
                else "",
                下载状态=d["状态"],
                本地文件=d["文件"],
                字节=d["字节"],
                文件格式=d["格式"],
            )
        )
        if d["文件"].lower().endswith(".bin"):
            note(
                "文件扩展名核验",
                a,
                d["文件"] + "，实际格式 " + d["格式"] + "，保留原名",
            )
    clean_rows.sort(key=lambda x: x["日期"], reverse=True)
    events.sort(key=lambda x: x["日期"], reverse=True)
    changes = [r for r in clean_rows if r["课程调整"]]
    if any(
        BRACKETS.search(x[k]) or "\n" in x[k] or "\r" in x[k]
        for x in clean_rows
        for k in ("标题", "正文", "通知人")
    ):
        raise ValueError("清洗后仍存在换行或圆括号")
    if any(core(x["标题"]) != core(notices[x["详情链接"]]["标题"]) for x in clean_rows):
        raise ValueError("标题字符不一致")
    dest.mkdir(exist_ok=True, parents=True)
    tables = [
        ("教学通知", clean_rows, list(clean_rows[0])),
        ("通知事件", events, list(events[0])),
        ("课程调整", changes, list(clean_rows[0])),
        (
            "附件明细",
            files,
            list(files[0]) if files else ["链接"],
        ),
        ("独立附件", unique_files, list(unique_files[0]) if unique_files else ["链接"]),
        ("核对记录", review, ["检查项", "日期", "标题", "详情链接", "处理"]),
    ]
    for name, rows, fields in tables:
        path = dest / (name + ".csv")
        write(path, rows, fields)
        if len(read(path)) != len(rows):
            raise ValueError("回读校验失败 " + name)
    stats = Counter(r["通知人"] for r in clean_rows)
    lines = [
        "# 福州大学教务通知清洗记录",
        "",
        f"发布日从 {clean_rows[-1]['日期']} 到 {clean_rows[0]['日期']}。共 {len(failures)} 条读取失败，其中 {sum('sso.fzu.edu.cn' in x['错误'] for x in failures)} 条跳转到统一认证，均未纳入统计。",
        "",
        "| 数据表 | 行数 | 每行代表 |",
        "|---|---:|---|",
    ]
    for (name, rows, _), unit in zip(
        tables,
        [
            "一个发布链接",
            "同日、原始标题和正文完全相同的一组发布",
            "标题包含「课程调整」的一条通知，含完整正文",
            "通知与附件之间的一条关联",
            "一个附件链接",
            "一项检查结果，同一通知可能出现多次",
        ],
    ):
        lines.append(f"| [{name}]({name}.csv) | {len(rows)} | {unit} |")
    lines += [
        "",
        "## 数据处理",
        "",
        "- 正文从 HTML 还原，去掉多余空白、换行和中英文圆括号。逐条比对原始文字，保留括号内的内容。日期统一为 YYYY-MM-DD。",
        f"- 共有 {sum(bool(BRACKETS.search(r['标题'])) for r in raw)} 个标题含圆括号。原文、原始 HTML 和原附件均未改动，按详情链接可以回查。",
        f"- 分析发布频率时使用教学通知表。统计独立事件时使用通知事件表，保留所有来源链接。按正文直接去重会得到 {len(bodies)} 条，可能误合并跨学年通知。",
        f"- 附件有 {sum(a['下载次数'] == '' for a in files)} 条缺少下载次数，保留为空。下载量分析按独立链接计算，排除缺失值。各部门共用的链接不能直接重复加总。",
        f"- 列表显示「教学通知」的 {stats['教学通知']} 条记为部门未明确，仍保留原通知人。",
        "",
        f"按附件链接去重后，{len(unique_files)} 个链接中有 {sum(x['下载次数'] != '' for x in unique_files)} 个有可用计数。文件格式列来自本地文件头或 Office 内部目录。原文件不在本地时标为未核验。",
        "",
        "## 按原始通知人统计",
        "",
        "| 通知人 | 发布数 | 占比 |",
        "|---|---:|---:|",
    ]
    lines += [f"| {k} | {v} | {v / len(raw):.2%} |" for k, v in stats.most_common()]
    lines += [
        "",
        "## 复现",
        "",
        "在 foundation2 目录运行 `python -m analysis.clean_fzu`，使用本地原始 CSV 重新生成这组文件，不访问网络。",
    ]
    (dest / "README.md").write_text("\n".join(lines) + "\n", encoding="utf8")
    print("\n".join(lines[:13]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    out = args.output or args.source / "清洗结果"
    if out.resolve() == args.source.resolve():
        parser.error("输出目录不能与原始目录相同")
    run(args.source, out)
