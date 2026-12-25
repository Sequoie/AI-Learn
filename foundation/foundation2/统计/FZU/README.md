# 福州大学教务处 · 教学通知

[教学通知列表](https://jwch.fzu.edu.cn/jxtz.htm) · [采集程序](../../crawlers/fzu.py) · [离线测试](../../tests/test_fzu.py)

## 采集步骤

在 `foundation/foundation2` 目录下运行，使用 Python 3.11 以上版本。先执行 `python -m pip install -r requirements.txt` 安装缺少的依赖。

```bash
python -m crawlers.fzu collect --limit 5
python -m crawlers.fzu check
```

从教学通知列表选一条，对照网站检查日期、通知人、标题和正文结尾。遇到带附件的通知，再核对附件名称、链接和下载次数。确认无误后继续。

```bash
python -m crawlers.fzu collect --limit 520
python -m crawlers.fzu check
```

目标按已有的非空正文累计。按 Ctrl+C 暂停后，可以重复上一条采集命令续跑。程序按详情链接去重，顺着“下页”链接翻页。默认每次请求至少间隔 1.2 秒，遇到网站限制会停止。`collect` 只读取通知页和下载计数，不下载附件文件。

## 输出文件

| 文件 | 记录内容 |
| --- | --- |
| 教学通知.csv | 每条通知一行，保留纯文本、正文 HTML、列表来源、附件 JSON 和本地采集时间 |
| 附件明细.csv | 每个附件一行，用详情链接关联所属通知 |
| 待核对.csv | 已读到正文，但通知人或下载次数等字段不齐全 |
| 失败记录.csv | 详情页无法访问或未解析到正文的链接和原因 |

`python -m crawlers.fzu retry` 只重试失败和待核对的通知。站点没有提供计数的直链会保持空白，明确显示零次才记录为 0。若多条记录都缺同一个字段，应先对照网页检查解析规则。程序每十条保存一次，并在正常退出或键盘中断时保存进度。

`check` 只检查本地数据。字段齐全不代表网页内容已逐条核实。新数据与原来的历史 CSV 分开保存，采集阶段不运行绘图程序。

## 完整采集与附件下载

```bash
python -m crawlers.fzu all --limit 520
python -m crawlers.fzu check
```

`all` 从现有 CSV 续跑，收集至少 520 条正文和至少 500 条字段齐全的记录。达到目标后才开始下载附件，以保留本次下载前记录的次数。需要统一认证的页面会记入失败记录，不计入公开样本。连续五次其他读取失败或遇到访问限制时暂停。

附件留在本地的 `附件/`，文件名前缀来自链接，以免同名文件相互覆盖。每个不同链接在 `下载记录.csv` 中占一行。下载中断后再执行同一条命令，已成功且大小一致的文件会跳过，未完成的文件从头重下。单独补下载可运行 `python -m crawlers.fzu attachments`。此命令只下载附件，不改教学通知表。

同一时间只运行一个采集进程。复核时先看失败原因、日期范围、重复正文和缺失计数，再决定清洗规则。正文 HTML 与提取的文本都保留，暂不去括号、不填缺失值、不合并相同标题。

## 清洗与复现

在原始 CSV 所在项目中从 foundation2 执行 `python -m analysis.clean_fzu`，清洗结果会单独保存。直接查看 [Notebook](../../FZU_Analysis_2026.ipynb) 时只需[公开数据](公开数据/)，无需重新下载附件。
