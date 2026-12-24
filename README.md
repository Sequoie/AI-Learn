# AI-Learn

**西二在线 · 2026 AI 方向考核**　 /　[Sequoie](https://github.com/Sequoie)　 /　[题目与学习资料](https://github.com/west2-online/learn-AI/tree/main/docs/work-2026/foundation)

从四个 Python 命令行练习开始，这里记录了我做数据分析、跑本地模型和写待办清单时用到的代码、数据和实验结果。

| 作业 | 内容 | 直接查看 |
| :--- | :--- | :--- |
| [01　Python 基础](foundation/foundation1/) | 自动对战、校园剧情、宝可梦对战、宠物商店 | [启动菜单](foundation/foundation1/run.py) · [学习笔记](foundation/foundation1/Document.md) |
| [02　数据采集与分析](foundation/foundation2/) | **阶段成果** · 教务通知分析、天气数据、开源之夏索引、NumPy 练习 | [分析笔记本](foundation/foundation2/FZU_Analysis.ipynb) · [结果图表](foundation/foundation2/results/) |
| [03　大模型与应用](foundation/foundation3/) | DeepSeek 问答、三个本地模型实验、Memento 待办清单 | [问答记录](foundation/foundation3/task1/) · [实验报告](foundation/foundation3/task2/) · [应用](foundation/foundation3/task4/) |

## Foundation 2 还差哪些数据？

教务通知有 840 个不同的链接，原表里的正文被截断了。还要重新采集至少 500 条完整正文，核实发布部门和附件下载次数。知乎还缺 20 个问题各 10 条有效回答，开源之夏只整理了 104 个项目的索引，详情字段和接口采集还没完成。[各题进度和数据来源](foundation/foundation2/README.md)

## 「就在今天！」说的是赢了还是输了？

这条朋友圈配的是 BLG 夺冠截图。只给模型看文字时，它把「败后破防」排在第一位。把比赛结果写进配文后，「夺冠狂喜」从最后一名变成第一名。

[![相同四个候选标签在两种配文下的得分](foundation/foundation3/task2/blg_scores.png)](foundation/foundation3/task2/README.md)

[查看九个代码单元的执行记录](foundation/foundation3/task2/AI_Experiments.ipynb) · [查看 Memento 的接口和测试](foundation/foundation3/task4/docs/API.md)

## 从命令行开始

在仓库根目录运行下面两行就能打开第一个作业的菜单。四个项目只用 Python 标准库，其他作业的依赖和启动方式分别写在各自的目录里。

```bash
cd foundation/foundation1
python3 run.py
```

代码修改、测试和文档整理使用了 Codex 辅助。Memento 的开发过程和联调问题记在[开发记录](foundation/foundation3/task4/docs/Reflection.md)里。
