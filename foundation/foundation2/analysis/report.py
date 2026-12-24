"""按 # %% 划分为 Notebook 单元，也可直接在本地执行。"""

# %% md
# 福州大学教学通知分析
#
# 按详情链接去重，每个链接算一条发布记录，同一标题可能在不同栏目发布。旧表仅保存截断的 HTML，正文不作推断。部门根据详情链接中的栏目编号匹配，历史数据中它代表发布栏目，不能直接等同于实际署名。实时表有至少 500 条有效记录时优先使用该表。
# %%
from pathlib import Path
import json
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import font_manager
from IPython.display import display, Image

root = Path.cwd()
if root.name == "analysis":
    root = root.parent
data = root / "data"
out = root / "results"
out.mkdir(exist_ok=True)
fonts = {f.name for f in font_manager.fontManager.ttflist}
font = next(
    (
        f
        for f in [
            "Hiragino Sans GB",
            "Heiti SC",
            "PingFang SC",
            "Microsoft YaHei",
            "Noto Sans CJK SC",
            "SimHei",
            "Arial Unicode MS",
        ]
        if f in fonts
    ),
    "DejaVu Sans",
)
plt.rcParams.update(
    {
        "font.family": font,
        "axes.unicode_minus": False,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#c8d2dc",
        "text.color": "#17344c",
        "axes.labelcolor": "#17344c",
        "axes.titleweight": "bold",
        "axes.titlepad": 13,
        "font.size": 11,
    }
)
blue, green, orange = "#285a91", "#098579", "#d57439"


def chart(fig, name):
    path = out / (name + ".png")
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    display(Image(filename=str(path), width=860))


def export(frame, name):
    frame.to_csv(out / (name + ".csv"), index=False, encoding="utf-8-sig")


src = data / "fzu_history.csv"
live = data / "fzu_live.csv"
if live.exists() and pd.read_csv(live)["正文"].notna().sum() >= 500:
    src = live
df = pd.read_csv(src, keep_default_na=False).drop_duplicates("详情链接").copy()
df["日期"] = pd.to_datetime(df["日期"], errors="coerce")
dated = df.dropna(subset=["日期"]).copy()
print(
    "数据源",
    src.name,
    "共",
    len(df),
    "条，有效日期",
    len(dated),
    "条，完整正文",
    df["正文"].ne("").sum(),
    "条",
)
print("统计区间", dated.日期.min().date(), "至", dated.日期.max().date())
print("部门来源", df["来源"].value_counts().to_dict())
# %% md
# 一、哪些栏目发布得最多？
#
# 未识别的栏目保留在分母里。对历史表，列名“通知人”仅表示栏目推断结果。
# %%
freq = df["通知人"].value_counts().rename_axis("栏目").reset_index(name="数量")
freq["占比%"] = (freq["数量"] / len(df) * 100).round(2)
export(freq, "departments")
print(freq.to_string(index=False))
fig, ax = plt.subplots(figsize=(9, 4))
bars = ax.barh(freq["栏目"], freq["数量"], color=[green] + [blue] * (len(freq) - 1))
ax.invert_yaxis()
ax.bar_label(
    bars,
    labels=[f"{n}  ({r:.1f}%)" for n, r in zip(freq["数量"], freq["占比%"])],
    padding=5,
)
ax.set_xlim(0, freq["数量"].max() * 1.3)
ax.set_title("教学通知按发布栏目分布（条）", loc="left")
chart(fig, "departments")
print("前两个栏目合计占比", f"{freq['数量'].head(2).sum() / len(df):.1%}")
# %% md
# 二、哪些通知涉及课程调整？
#
# 用标题精确包含“课程调整”筛选，保留日期、标题、详情链接、摘要及可获取的正文。仅写“调课”或“停课”的其他标题不会计入。历史摘要按原文手工核对，不能替代完整正文。
# %%
changes = df[df.标题.str.contains("课程调整", regex=False)].sort_values("日期")
export(changes, "course_changes")
print(
    "命中",
    len(changes),
    "条，摘要或正文可用",
    ((changes.调课摘要 != "") | (changes.正文 != "")).sum(),
    "条",
)
print(changes[["日期", "标题", "调课摘要"]].to_string(index=False))
fig, ax = plt.subplots(figsize=(9, 2.7))
byyear = changes.groupby(changes.日期.dt.year).size()
if len(byyear):
    ax.bar_label(ax.bar(byyear.index.astype(str), byyear, color=green, width=0.48))
    ax.set_ylim(0, byyear.max() + 1.5)
ax.set_title("课程调整通知按发布年份统计（条）", loc="left")
chart(fig, "changes")
# %% md
# 三、哪些部门的附件下载量较高？
#
# 每个附件单独拆行。没有下载次数的附件不能记作零次。仅在获得数值后比较各栏目的下载次数中位数，避免极少数热门附件主导结果。
# %%
files = pd.DataFrame(
    [
        {"栏目": r.通知人, "通知": r.详情链接, **f}
        for r in df.itertuples()
        for f in json.loads(r.附件)
    ],
    columns=["栏目", "通知", "名称", "链接", "下载次数"],
)
files["下载次数"] = pd.to_numeric(files["下载次数"], errors="coerce")
export(files, "attachments")
valid = files.dropna(subset=["下载次数"])
print("附件记录", len(files), "有下载次数", len(valid))
fig, ax = plt.subplots(figsize=(9, 3.2))
if valid.empty:
    print(
        "下载次数字段全部缺失，无法判断下载量和发布部门的关系。下图只展示记录覆盖情况。"
    )
    vals = files.groupby("栏目").size().sort_values()
    ax.set_title("按栏目留存的附件记录数（非下载次数）", loc="left")
else:
    vals = valid.groupby("栏目")["下载次数"].median().sort_values()
    print(valid.groupby("栏目")["下载次数"].agg(["count", "median", "mean"]).round(2))
    ax.set_title("各栏目已知附件下载次数中位数", loc="left")
if len(vals):
    ax.bar_label(ax.barh(vals.index, vals.values, color=orange), padding=4)
else:
    ax.text(0.5, 0.5, "没有附件记录", ha="center")
chart(fig, "attachments")
# %% md
# 四、什么时候通知最密集？
#
# 按发布日期汇总，缺日期记录不进入时间统计。空白日期表示样本里未观察到记录。学期边界每年不同，按自然月观察集中期。
# %%
days = dated.groupby("日期").size().rename("数量").asfreq("D", fill_value=0)
export(days.reset_index(), "daily")
monthly = dated.groupby(dated.日期.dt.month).size().reindex(range(1, 13), fill_value=0)
print(
    "单日最多",
    days.idxmax().date(),
    int(days.max()),
    "条。按月累计前三位",
    monthly.nlargest(3).to_dict(),
)
fig, (a, b) = plt.subplots(2, 1, figsize=(10, 5.7), layout="constrained")
a.vlines(days.index, 0, days.values, color=blue, linewidth=0.9)
a.set_title("每日发布量（条）", loc="left")
b.bar(
    monthly.index,
    monthly,
    color=np.where(monthly.index.isin(monthly.nlargest(3).index), green, blue),
)
b.set_xticks(monthly.index)
b.set_title("各自然月累计发布量（条）", loc="left")
chart(fig, "peaks")
print(
    "样本最密集的月份为",
    monthly.idxmax(),
    "月。首尾年份可能只覆盖部分月份，不宜直接推断整学年规律。",
)
# %% md
# 五、自由探索 · 周末发布频率是否低于工作日？
#
# 工作日和周末天数不同，先把每一天都纳入区间，再比较日均值。这里只按星期划分，不校正法定调休。
# %%
week = days.groupby(np.where(days.index.weekday < 5, "周一至周五", "周六至周日")).agg(
    ["size", "sum", "mean"]
)
print(week.round(3))
print("样本中日均发布更频繁的时段为", week["mean"].idxmax())
export(week.rename_axis("时段").reset_index(), "weekday")
