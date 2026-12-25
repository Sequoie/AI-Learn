# Foundation 3 · 大模型与应用

[仓库首页](../../README.md) · [作业要求](https://github.com/west2-online/learn-AI/blob/main/docs/work-2026/foundation/foundation3.md)

这部分记录三个问题。模型会怎样处理缺少条件的提问？换一句配文，模型的判断会改变多少？把输出交给程序时，又该检查什么？

| 作业 | 核心内容 | 查看结果 |
| --- | --- | --- |
| 01 · DeepSeek 问答 | 用五个日常问题，分别检查条件、语气、事实、目标和空间约束。 | [原始提问与回答摘录](task1/) |
| 02 · 本地模型实验 | 用 mDeBERTa 做零样本分类，BERT 做中文填空，Qwen 做指令跟随。 | [实验报告](task2/) · [Notebook](task2/AI_Experiments.ipynb) |
| 04 · Memento | 用 Vue 3、FastAPI 和 SQLite 实现单人待办清单，验证任务状态和数据持久化。 | [启动应用](task4/) · [接口文档](task4/docs/API.md) · [开发记录](task4/docs/Reflection.md) |

原题已废弃作业 3，因此保留 01、02、04 的编号。

## 一条配文，两次判断

我发“就在今天！”时配了一张 BLG 夺冠截图。实验里分类器只能读取文字。我把截图里的比赛结果写进配文，候选标签和模板保持不变。

[![四个情绪标签在补充比赛结果前后的相对得分](task2/blg_scores.png)](task2/)

“夺冠狂喜”从第四位升到第一位。输入中直接出现了“夺冠”一词，这个例子还不能区分比赛背景和词语重合各自的影响。

## 从模型输出到程序输入

同一条动态交给 Qwen 后，它写出了庆祝胜利的情绪和原因，但返回的字符串没能通过 JSON 解析。[查看原文与检查结果](task2/qwen_format.png)

Memento 是独立的待办应用。它用接口测试检查空标题、翻页、批量修改和删除后的可见性。[查看测试代码](task4/tests/test_api.py)

## 材料范围

Notebook 保留了九个代码单元的输出。可直接查看 JupyterLab 中的[情绪分类](task2/classification_output.png)、[中文填空](task2/bert_output.png)和[指令跟随](task2/qwen_output.png)截图。

Memento 的[开发记录](task4/docs/Development.md)整理了实现、联调和六组测试。原始开发对话未找回，尚缺作业要求的对话链接或完整导出。
