# Foundation 2 · 数据采集与分析

[仓库首页](../../README.md) · [作业要求](https://github.com/west2-online/learn-AI/blob/main/docs/work-2026/foundation/foundation2.md) · [教务分析 Notebook](FZU_Analysis_2026.ipynb) · [数值练习图集](results/Foundation2_Morandi.pdf)

## 数据集与范围

| 数据来源 | 仓库里的结果 | 阅读时需要注意 |
| --- | --- | --- |
| [福大教务处](统计/FZU/) | 520 条发布记录，合并为 516 个事件，另有 410 个独立附件。 | 105 个受限链接未纳入样本。5 个附件没有下载计数。 |
| [开源之夏](统计/开源之夏/) | [104 个经典模式项目](统计/开源之夏/项目.csv)，每个项目都包含技术标签、简述和产出要求。 | 104 份申请书均通过格式检查，PDF 只保存在本地。 |
| [Open-Meteo](crawlers/weather.py) | 旗山校区 2024 年的 [8,784 条小时记录](data/weather_hourly.csv) 和 [366 条日记录](data/weather_daily.csv)。 | 采用 ERA5 再分析数据，按上海时区划分日期。 |

知乎已找到 20 个候选问题，每题 10 条有效回答仍待核验。B-Wiki 和历年培养方案两项加分题尚未收录。

## 教务通知怎样统计

一次发布对应一条记录，同一事项可能在多个栏目发布。分析发布频率时保留全部记录，统计独立事件时合并重复项。附件按链接去重，只用有计数的 405 个附件计算下载量，中位数为 1,357 次。

三个年度的 9 月合计发布 89 条通知。“教学运行”和“教研教改”各发布 20 条，但分别只占各自全部通知的 10.3% 和 48.8%。按部门内部占比比较，能看出后者的发布时间更集中。

![各部门逐月发布份额](统计/FZU/分析结果/图09_各部门发布量在一年中的分布.png)

在 15 条标题含“课程调整”的通知中，发布日期距首个放假或停课日的中位数为 5 天。[查看调课明细](统计/FZU/公开数据/课程调整.csv)

[采集说明](统计/FZU/README.md) · [公开数据](统计/FZU/公开数据/) · [统计表与九张图](统计/FZU/分析结果/) · [离线报告](FZU_Report.html)

## 数值练习与图像处理

| 练习 | 如何验证结果 |
| --- | --- |
| [Logistic 函数](results/logistic.png) | 用同一条标准曲线作参照，每次只改变 L、k 或 x₀，比较上限、陡峭程度和中点位置。 |
| [矩阵切片与缩放](results/matrix.png) | 复制中心 4 × 4 子矩阵，将大于 75 的元素置零。转为浮点型后原地乘以 0.8，最大值为 60，零基索引为 (7, 5)。 |
| [广播与距离](results/distance.png) | 计算 5 × 8 个点对的欧氏距离。随机种子为 2026 时，B5 和 B7 到 A 组的最短距离小于 20。B3 和 B4 坐标相同，所以两列距离相同。 |
| [图像处理](results/filters.png) | 灰度图的三个通道相等，增强饱和度后像素不变。先应用复古滤镜再增强，色彩差异就能看出来。左右渐变各占 20 像素。 |

[计算代码](analysis/numeric.py) · [绘图代码](analysis/build.py) · [矩阵](results/matrix.csv) · [距离表](results/distance.csv) · [数值输出](results/numpy.txt)

## 怎样复现

在本目录创建环境。下面的测试和绘图使用已有数据，无需重新采集。

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest tests.test_all tests.test_numeric tests.test_ospp tests.test_ospp_proposals -v
python -m analysis.build
```

- **教务分析**　运行 `python -m jupyterlab FZU_Analysis_2026.ipynb`，按顺序执行单元格，可用公开表重建九张图。
- **天气数据**　只有需要更新两张 CSV 时才运行 `python -m crawlers.weather`。脚本在一次请求中获取 10 个小时变量和 5 个每日变量，并将总云量字段从 `cloud_cover` 改名为 `cloud_cover_total`。地点为北纬 26.05942°、东经 119.198°。
