# AI-Learn

我把西二在线 AI 方向的练习分成三个部分。下面可以直接打开代码、实验记录和应用说明。

| 目录 | 做了什么 | 从哪里看起 |
| --- | --- | --- |
| [01 · Python 基础](foundation/foundation1/) | 用同一个命令行菜单启动四个小项目，练习流程控制、对象建模和状态管理。 | [启动菜单](foundation/foundation1/run.py) · [学习笔记](foundation/foundation1/Document.md) |
| [02 · 数据采集与分析](foundation/foundation2/) | 整理福大教务通知、开源之夏项目和旗山校区天气，再用 NumPy 和 Matplotlib 做数值实验。 | [教务分析](foundation/foundation2/FZU_Analysis_2026.ipynb) · [数值练习图集](foundation/foundation2/results/Foundation2_Morandi.pdf) |
| [03 · 大模型与应用](foundation/foundation3/) | 记录 DeepSeek 问答，完成三组本地模型实验，开发 Memento 待办清单。 | [实验记录](foundation/foundation3/task2/AI_Experiments.ipynb) · [Memento](foundation/foundation3/task4/) |

## 两个值得复查的结果

### 教务通知最集中在什么时候？

2024 至 2026 年采集的 520 条公开通知中，三个年度的发布高峰都在 9 月。最密集的连续七天是 2025 年 9 月 6 日至 12 日，共发布 19 条。将跨栏目重复发布的通知合并后，这一周对应 18 个事件。

[![2024 至 2026 年福大教务通知逐月发布量](foundation/foundation2/统计/FZU/分析结果/图02_逐月通知发布量（条）.png)](foundation/foundation2/统计/FZU/分析结果/)

### “就在今天！”表达的是哪种情绪？

这句配文原本配了一张 BLG 夺冠截图。只给模型看文字时，四个候选标签中排在第一位的是“败后破防”。把比赛结果写进配文后，“夺冠狂喜”从第四位升到第一位。[查看实验过程](foundation/foundation3/task2/)

[![两种配文下四个候选标签的得分](foundation/foundation3/task2/blg_scores.png)](foundation/foundation3/task2/AI_Experiments.ipynb)

## 本地运行

从仓库根目录打开第一个练习。四个项目都只用 Python 3.11 及以上版本的标准库。

```bash
cd foundation/foundation1
python3 run.py
```

数据分析的依赖和重绘命令见 [Foundation 2](foundation/foundation2/)。Memento 的接口和联调过程见 [API 文档](foundation/foundation3/task4/docs/API.md) 和 [开发记录](foundation/foundation3/task4/docs/Reflection.md)。

[西二在线作业与学习资料](https://github.com/west2-online/learn-AI/tree/main/docs/work-2026/foundation) · 代码修改、测试与文档整理使用了 Codex 辅助。
