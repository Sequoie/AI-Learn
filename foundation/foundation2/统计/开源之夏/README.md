# 开源之夏 2026 · 经典模式

[返回 Foundation 2](../../README.md) · [项目列表](https://summer.ospp.ac.cn/org/projectlist) · [项目明细](项目.csv) · [数量核验](核验.csv)

2026 年 12 月 25 日，接口返回 104 个项目，采集表中有 104 个不同的项目编号。将中英文难度标签合并统计后，进阶 93 个，基础 11 个。表中保留了原始标签。

## 从列表到申请书

1. [项目采集脚本](../../crawlers/ospp.py)通过 Requests 分页读取列表，结合公开页面提取详情。项目名、难度、技术标签、简述和产出要求均无缺失。
2. [申请书脚本](../../crawlers/ospp_proposals.py)按项目编号定位查看入口，直接从浏览器响应读取 PDF。项目表的“申请书链接”列因此留空。
3. 将文件名与项目编号逐一比对。104 份文件全部通过 PDF 格式检查，没有缺失或多余编号。文件合计 138.28 MiB，只在本地保存。

## 验证

在 `foundation/foundation2` 目录运行以下命令，检查分页、去重、字段提取、断点续传和 PDF 响应处理。

```bash
python -m unittest tests.test_ospp tests.test_ospp_proposals -v
```

[项目测试](../../tests/test_ospp.py) · [申请书测试](../../tests/test_ospp_proposals.py)

## 重新采集前

当前版本的 `crawlers/ospp.py` 启动时仍读取旧索引 `data/ospp_index.csv`，仓库只保留了新版项目明细。直接运行该脚本的命令行入口会因缺少旧索引而中断。查看现有数据和运行上面的两组测试不依赖旧索引。
