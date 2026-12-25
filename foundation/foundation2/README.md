# Foundation 2 · 数据采集与分析

[返回首页](../../README.md) · [题目](https://github.com/west2-online/learn-AI/blob/main/docs/work-2026/foundation/foundation2.md) · [教务分析 Notebook](FZU_Analysis_2026.ipynb)

## 进度与缺项

| 题目 | 这次保留的结果 | 还要补的部分 |
| --- | --- | --- |
| [福大教务](统计/FZU/) | 520 条发布、516 个事件、410 个独立附件和 9 张图 | 5 个直链没有计数，105 个受限链接未纳入样本 |
| [知乎](https://www.zhihu.com/topic/19554298/top-answers) | 已找到 20 个候选问题。旧记录缺标题，未收录 | 登录后核对问题和回答，每题采集 10 条有效回答 |
| [开源之夏](统计/开源之夏/) | [104 个项目](统计/开源之夏/项目.csv)，含技术标签、项目简述及产出要求 | 104 份申请书已下载，本地保存 |
| [旗山校区天气](https://open-meteo.com/en/docs/historical-weather-api) | 2024 年共 [8,784 行小时数据](data/weather_hourly.csv)和 [366 行日数据](data/weather_daily.csv) | 已使用 ERA5 模型完成全年数据采集与完整性验证 |
| 数值练习 | [Logistic、矩阵、广播与滤镜](results/Foundation2_Morandi.pdf) | [数值结果](results/numpy.txt) |
| B-Wiki 加分题 | 暂未收录 | 分页采集还没有联网验证 |

## 教务通知分析

[Notebook](FZU_Analysis_2026.ipynb) · [公开数据](统计/FZU/公开数据/) · [调课明细](统计/FZU/公开数据/课程调整.csv) · [统计表和图](统计/FZU/分析结果/) · [离线网页版](FZU_Report.html)

9 月共 89 条，三年里每年都是发布高峰。教学运行和教研教改各贡献 20 条，但这只占教学运行全部记录的 10.3%，在教研教改则占 48.8%。

![各部门逐月发布份额](统计/FZU/分析结果/图09_各部门发布量在一年中的分布.png)

标题含“课程调整”的 15 条通知，距离首个放假或停课日的中位数为 5 天。下载量分析以独立链接为单位，405 个有计数附件的中位数为 1,357 次。

## 天气数据处理

天气旧表的表头里有两个 `time`，每行却只有一个时间值。[处理脚本](crawlers/weather.py)按上海时区拆分小时和日数据，检查同一天内重复的日值是否一致。导出时把接口的 `cloud_cover` 保存为 `cloud_cover_total`。

## 数值练习与图像处理

[四页图表](results/Foundation2_Morandi.pdf) · [计算代码](analysis/numeric.py) · [绘图代码](analysis/build.py) · [测试](tests/test_numeric.py)

| 练习 | 做法与结果 |
| --- | --- |
| [Logistic 函数](results/logistic.png) | 用同一条标准曲线作对照，分别改变 L、k 和 x₀，观察上限、增长速率和中点的变化。 |
| [矩阵操作](results/matrix.png) | 从 10 × 10 矩阵取中心 4 × 4 切片，把大于 75 的元素置零。转为浮点数后原地乘 0.8，最大值为 60，零基索引为 (7, 5)。 |
| [广播与距离](results/distance.png) | 通过广播计算 5 × 8 个欧氏距离，取每行最小值。随机种子为 2026 时，B5 和 B7 到 A 组的最短距离小于 20。 |
| [图像处理 Bonus](results/filters.png) | 将灰度数组扩展为 RGB，用矩阵乘法生成复古色，再比较饱和度增强效果，并通过切片在两侧各生成 20 像素渐变。 |

四张图采用雾蓝、灰绿和豆沙色。滤镜对照保留计算得到的像素值。灰度图的三个通道相等，增强饱和度没有明显变化，转为复古色后差异就能看出来。

在 Foundation 2 目录运行以下命令，检查计算结果并重新生成图表。

```bash
python -m unittest tests.test_numeric -v
python -m analysis.build
```

## 离线复现

从本目录启动 JupyterLab，按顺序运行全部单元格即可用公开表重建 9 张图。离线测试使用本地数据和模拟响应。数值练习可单独执行 `python -m analysis.build`，结果保存在 `results/`。

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v
python -m jupyterlab FZU_Analysis_2026.ipynb
```

需要重新请求 Open-Meteo 时，单独运行 `python -m crawlers.weather`。成功后会更新两张天气表，复查旧数据时可以跳过这一步。

## 教务处采集

[试跑步骤和字段说明](统计/FZU/README.md) · [采集脚本](crawlers/fzu.py) · [离线测试](tests/test_fzu.py)
