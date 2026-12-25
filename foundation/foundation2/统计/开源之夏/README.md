# 开源之夏 2026

[项目数据](项目.csv) · [核验记录](核验.csv) · [项目官网](https://summer.ospp.ac.cn/org/projectlist)

本次采集了经典模式下的 104 个项目，其中基础项目 11 个，进阶项目 93 个。

## 采集方式

通过开发者工具找到项目列表接口，使用 Requests 分页获取数据。
项目简述和产出要求结合接口与公开页面提取，按项目编号去重。

申请书通过 Playwright 获取浏览器返回的 PDF 文件，以项目编号命名，
中断后可以继续下载。

## 结果

| 内容 | 数量 |
| :--- | ---: |
| 项目 | 104 |
| 重复编号 | 0 |
| 必需字段缺失 | 0 |
| 申请书 | 104 |

申请书直接从网页响应中获取，因此 CSV 中的申请书链接留空。
PDF 共 138.28 MiB，仅保存在本地。

## 代码

- [项目采集](../../crawlers/ospp.py)
- [申请书下载](../../crawlers/ospp_proposals.py)
- [项目测试](../../tests/test_ospp.py)
- [下载测试](../../tests/test_ospp_proposals.py)

在 Foundation 2 目录运行：

```bash
python -m unittest tests.test_ospp tests.test_ospp_proposals -v
```
