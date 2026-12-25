# Foundation 2 · 数据采集与分析

[返回首页](../../README.md) · [题目](https://github.com/west2-online/learn-AI/blob/main/docs/work-2026/foundation/foundation2.md) · [教务分析 Notebook](FZU_Analysis_2026.ipynb)

## 进度与缺项

| 题目 | 这次保留的结果 | 还要补的部分 |
| --- | --- | --- |
| [福大教务](统计/FZU/) | 520 条发布、516 个事件、410 个独立附件和 9 张图 | 5 个直链没有计数，105 个受限链接未纳入样本 |
| [知乎](https://www.zhihu.com/topic/19554298/top-answers) | 已找到 20 个候选问题。旧记录缺标题，未收录 | 登录后核对问题和回答，每题采集 10 条有效回答 |
| [开源之夏](https://summer.ospp.ac.cn/org/projectlist) | [经典模式项目索引](data/ospp_index.csv)有 104 个不同编号，包含名称、难度和详情链接 | 验证分页接口，补技术标签、项目简述和预期产出 |
| [旗山校区天气](https://open-meteo.com/en/docs/historical-weather-api) | 2024 年共 [8,784 行小时数据](data/weather_hourly.csv)和 [366 行日数据](data/weather_daily.csv) | 已核对旧表和模拟请求，新版脚本还没在线复跑 |
| 数值练习 | [矩阵、广播、滤镜与 Logistic 曲线](analysis/numeric.py)均可离线运行 | [数值结果](results/numpy.txt) |
| B-Wiki 加分题 | 暂未收录 | 分页采集还没有联网验证 |

## 教务通知分析

[Notebook](FZU_Analysis_2026.ipynb) · [公开数据](统计/FZU/公开数据/) · [调课明细](统计/FZU/公开数据/课程调整.csv) · [统计表和图](统计/FZU/分析结果/) · [离线网页版](FZU_Report.html)

9 月共 89 条，三年里每年都是发布高峰。教学运行和教研教改各贡献 20 条，但这只占教学运行全部记录的 10.3%，在教研教改则占 48.8%。

![各部门逐月发布份额](统计/FZU/分析结果/图09_各部门发布量在一年中的分布.png)

标题含“课程调整”的 15 条通知，距离首个放假或停课日的中位数为 5 天。下载量分析以独立链接为单位，405 个有计数附件的中位数为 1,357 次。

## 两个容易忽略的细节

天气旧表的表头里有两个 `time`，每行却只有一个时间值。[处理脚本](crawlers/weather.py)按上海时区拆分小时和日数据，检查同一天内重复的日值是否一致。导出时把接口的 `cloud_cover` 保存为 `cloud_cover_total`。

图像练习中，灰度图增加饱和度后看不出变化。三个通道原本就相等，和灰度基准的差都是零。给图像加上复古色调后再增强饱和度，就能看出差别。

![灰度与复古色滤镜对比](results/filters.png)

[Logistic 参数对比](results/logistic.png) · [矩阵结果](results/matrix.csv) · [点集距离](results/distance.csv)

## 离线复现

从本目录启动 JupyterLab，按顺序运行全部单元格即可用公开表重建 9 张图。离线测试使用本地数据和模拟响应。旧版 [840 条历史链接分析](FZU_Analysis.ipynb) 及其 results 目录单独保留。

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
