# Foundation 2 · 数据采集与分析

[返回首页](../../README.md) · [题目](https://github.com/west2-online/learn-AI/blob/main/docs/work-2026/foundation/foundation2.md) · [教务分析 Notebook](FZU_Analysis.ipynb)

## 进度与缺项

| 题目 | 这次保留的结果 | 还要补的部分 |
| --- | --- | --- |
| [福大教务](https://jwch.fzu.edu.cn/jxtz.htm) | [历史表](data/fzu_history.csv)有 840 个不同的详情链接，838 条带日期，22 条有调课摘要 | 旧正文被截断，需要重新抓取至少 500 条完整正文，核对实际发布部门，补齐附件下载次数 |
| [知乎](https://www.zhihu.com/topic/19554298/top-answers) | 已找到 20 个候选问题。旧记录缺标题，未收录 | 登录后核对问题和回答，每题采集 10 条有效回答 |
| [开源之夏](https://summer.ospp.ac.cn/org/projectlist) | [经典模式项目索引](data/ospp_index.csv)有 104 个不同编号，包含名称、难度和详情链接 | 验证分页接口，补技术标签、项目简述和预期产出 |
| [旗山校区天气](https://open-meteo.com/en/docs/historical-weather-api) | 2024 年共 [8,784 行小时数据](data/weather_hourly.csv)和 [366 行日数据](data/weather_daily.csv) | 已核对旧表和模拟请求，新版脚本还没在线复跑 |
| 数值练习 | [矩阵、广播、滤镜与 Logistic 曲线](analysis/numeric.py)均可离线运行 | [数值结果](results/numpy.txt) |
| B-Wiki 加分题 | 暂未收录 | 分页采集还没有联网验证 |

## 教务通知集中在哪几天？

按详情链接去重后，同一事件在不同栏目各发一次会算两条。缺日期的两条只参与栏目统计。样本中，**2022 年 7 月 9 日**的通知最多，共 8 条。按自然月合并各年数据，9 月有 111 条，5 月有 110 条，只差一条。

![通知发布的时间分布](results/peaks.png)

[按星期统计](results/weekday.csv)时，我把区间内没有发布记录的日期也算进了分母。周一到周五共 1,030 天、750 条，平均每天 0.73 条。周末共 412 天、88 条，平均每天 0.21 条。这里没有校正法定调休，历史表也可能漏采。

- [调课明细](results/course_changes.csv)只匹配标题中的「课程调整」，只写了「停课」的通知不会被选中。
- [栏目统计](results/departments.csv)按链接中的栏目编号归类，不能据此确定每篇通知的实际署名。
- [附件表](results/attachments.csv)里的 19 个条目都缺下载次数。填成 0 会把「没有取到数据」误读成「无人下载」，所以暂时不做部门排名。

## 两个容易忽略的细节

天气旧表的表头里有两个 `time`，每行却只有一个时间值。[处理脚本](crawlers/weather.py)按上海时区拆分小时和日数据，检查同一天内重复的日值是否一致。导出时把接口的 `cloud_cover` 保存为 `cloud_cover_total`。

图像练习中，灰度图增加饱和度后看不出变化。三个通道原本就相等，和灰度基准的差都是零。给图像加上复古色调后再增强饱和度，就能看出差别。

![灰度与复古色滤镜对比](results/filters.png)

[Logistic 参数对比](results/logistic.png) · [矩阵结果](results/matrix.csv) · [点集距离](results/distance.csv)

## 离线复现

从本目录运行。安装依赖后，第一条 Python 模块命令会重新生成 Notebook、图表和统计表，测试使用本地文件和模拟响应。

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m analysis.build
python -m unittest discover -v
```

需要重新请求 Open-Meteo 时，单独运行 `python -m crawlers.weather`。成功后会更新两张天气表，复查旧数据时可以跳过这一步。
