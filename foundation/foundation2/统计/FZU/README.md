# 福大教务通知 · 采集与核对

[返回 Foundation 2](../../README.md) · [教学通知列表](https://jwch.fzu.edu.cn/jxtz.htm) · [采集代码](../../crawlers/fzu.py) · [附件下载](../../crawlers/fzu_files.py)

要复查图表，直接打开 [分析 Notebook](../../FZU_Analysis_2026.ipynb) 和 [公开数据](公开数据/)。要重新采集，先在 `foundation/foundation2` 下安装依赖，下面的命令都从该目录运行。

## 先核对五条通知

```bash
python -m crawlers.fzu collect --limit 5
python -m crawlers.fzu check
```

从列表选一条带附件的通知，对照网页核实发布日期、通知人、标题、正文末尾和附件信息。直链未提供下载次数时，采集表保留空值。只有网站明确显示零次才记为 0。

## 继续采集

| 命令 | 使用场景 |
| --- | --- |
| `python -m crawlers.fzu collect --limit 520` | 累计取得 520 条非空正文，记录附件信息，跳过文件下载。 |
| `python -m crawlers.fzu retry` | 重试失败或待核对的记录。 |
| `python -m crawlers.fzu all --limit 520` | 在正文和完整记录达到目标后下载附件，先保留下载前的计数。 |
| `python -m crawlers.fzu attachments` | 只补下载附件。已成功且大小一致的文件会跳过。 |
| `python -m crawlers.fzu check` | 离线核对当前记录。字段检查无法代替网页抽查。 |

每次只运行一个采集进程。脚本按详情链接去重，默认请求间隔至少 1.2 秒，每十条保存一次。按 Ctrl+C 暂停后，重复采集命令即可续跑。需要统一身份认证的页面不计入公开样本。

## 从原始数据到分析表

本地的 `教学通知.csv` 保留正文 HTML、文本和来源；`附件明细.csv` 用详情链接关联通知。缺字段的记录进入 `待核对.csv`，未取得正文的链接进入 `失败记录.csv`。附件文件和下载状态分别保存在 `附件/` 和 `下载记录.csv`。

取得原始表后运行 `python -m analysis.clean_fzu`。清洗脚本先按日期、标题和正文识别重复发布，再生成[公开样本](公开数据/)和[分析结果](分析结果/)。公开表省略了大部分正文，无法单独重建原始采集记录。

[清洗脚本](../../analysis/clean_fzu.py) · [通知测试](../../tests/test_fzu.py) · [附件测试](../../tests/test_fzu_files.py)
