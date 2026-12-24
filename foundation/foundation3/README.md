# Foundation 3 · 大模型与应用

[返回首页](../../README.md) · [原题](https://github.com/west2-online/learn-AI/blob/main/docs/work-2026/foundation/foundation3.md)

| 作业 | 我做了什么 | 记录 |
| --- | --- | --- |
| 01 · DeepSeek | 用五道题观察模型怎样处理缺失条件、角色要求和错误前提 | [提问与回答摘录](task1/) |
| 02 · 本地实验 | 用同一条朋友圈做分类和生成实验，再用 BERT 比较三种形容词对填空的影响 | [实验报告](task2/) · [运行输出](task2/AI_Experiments.ipynb) |
| 04 · Memento | 用 Vue 3、FastAPI 和 SQLite 做一个单人待办清单 | [启动说明](task4/) · [接口](task4/docs/API.md) · [开发反思](task4/docs/Reflection.md) |

原题已废弃作业 3，目录沿用原编号。

## 从回答到接口

在作业 2 里，Qwen 写出了「高兴」和「庆祝胜利」，但程序解析这条回复时得到 `False`。到作业 4，除了在浏览器里看清单能否正常使用，我还用[接口测试](task4/tests/test_api.py)检查参数错误、翻页、批量操作和删除后的状态。

目前作业 2 保留了执行输出和得分图，另需补运行截图。作业 4 保留了开发反思，完整开发对话或分享链接待补。
