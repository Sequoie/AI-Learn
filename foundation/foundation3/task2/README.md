# 三组本地实验 · 上下文怎样改变回答？

[返回 Foundation 3](../README.md) · [Notebook 执行记录](AI_Experiments.ipynb) · [绘图代码](figures.py)

三组实验各自只改变一个主要条件，分别看分类排序、填空候选和输出格式。每组只使用少量示例，结论仅限于这次输入和模型版本。

以下截图取自 JupyterLab 中已保存的 Notebook 输出。截图时没有重新加载模型或执行推理。

## 01　只看“就在今天！”，能看出我在庆祝吗？

我发这条朋友圈时配了一张 BLG 夺冠截图。mDeBERTa 只接收文字，所以第二次输入时，我把截图里的比赛结果写进了配文。分类模板和四个候选标签保持一致。

![原文首选败后破防，补充比赛结果后首选夺冠狂喜](blg_scores.png)

<details>
<summary>查看 JupyterLab 截图 · 分类输入、四个候选标签和两次预测的得分</summary>

![分类输入、四个候选标签和两次预测的得分](classification_output.png)

</details>

我发这条动态是为了庆祝 BLG 夺冠。只看配文时，模型判断错了，补上比赛结果后才符合我的原意。原文得分最高的是“败后破防”（58.46%）。“夺冠狂喜”从 7.47% 升至 87.01%，增加 **79.54 个百分点**。分数反映给定标签之间的相对偏好，无法直接量化发帖人的心理状态。

新增文字与标签都含“夺冠”。下一步可以把输入改为“BLG 捧起了奖杯！就在今天！”，观察减少字面重合后排序是否保持。这个变体尚未运行。

<details>
<summary>课堂示例的分类结果</summary>

“今天西二活动室的空调冷得像冰窖，但我不仅没感冒，还顺手写出了没有 Bug 的代码。”这句话的四个标签依次为开心 52.78%、悲伤 30.85%、生气 9.60% 和凡尔赛 6.77%。这组标签与朋友圈实验不同，两组分数分开解读。

</details>

## 02　句子后面的词，会影响前面的填空吗？

我把衣服颜色换成 `[MASK]`，其余文字保持不变，只替换句末的形容词。BERT 可以同时读取空位左右两侧的文字。

![帅气、喜庆、庄重三种语境下的前五个候选字](bert_colors.png)

<details>
<summary>查看 JupyterLab 截图 · 三种形容词对应的前五个候选字和得分</summary>

![三种形容词对应的前五个候选字和得分](bert_output.png)

</details>

从“帅气”改为“喜庆”后，“红”从第四位升到第一位，得分由 9.55% 增至 53.69%。在“庄重”条件下，“黑”和“白”仅差 1.74 个百分点，只看首选会漏掉这个接近的次选。

## 03　能读懂的回复，程序也能用吗？

我让 Qwen2.5-0.5B-Instruct 回答同一个电竞问题，只更换系统指令。两次都关闭采样，最多生成 100 个新 token。

![解说员提示返回三个情绪词，结构化提示返回无法解析的字符串](qwen_format.png)

<details>
<summary>查看 JupyterLab 截图 · 两组指令、模型原文和 JSON 检查结果</summary>

![两组指令、模型原文和 JSON 检查结果](qwen_output.png)

</details>

解说员版本给出三个情绪词，语气接近列举。第二次要求模型只返回包含 `emotion` 和 `reason` 的 JSON 对象，模型返回了下面这段文字。

```text
情绪：高兴/兴奋(reason: "庆祝胜利")
```

整段文本从第一个字符就无法被 `json.loads` 解析，因此没有进入字段检查。Notebook 也保留了课堂的反话示例。模型回答“哈哈，那可是个笑话！不过我可不这么认为。”，表达了反对，未给出具体理由。

## 复现

**只重绘图片**　进入本目录，在有 Matplotlib 和中文字体的环境中运行 `python figures.py`。脚本从已保存的 Notebook 表格和文本输出读取数据，重建三张 PNG，不下载模型。保留执行输出，清空后需先重新运行实验。

**重新推理**　原记录来自 2026 年 12 月 25 日的 Mac CPU 环境，使用 PyTorch 2.8.0 和 Transformers 4.57.6。首次安装依赖需要联网。

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-local.txt
python -m jupyterlab AI_Experiments.ipynb
```

离线运行时，在启动 JupyterLab 前把 `F3_HOME` 设为包含 `models` 的父目录。未设置时从当前目录查找。缺少对应子目录时，加载函数会尝试访问 Hugging Face。

| 任务 | 本地权重目录 |
| --- | --- |
| 分类 | `models/mDeBERTa-v3-base-mnli-xnli` |
| 填空 | `models/bert-base-chinese` |
| 生成 | `models/Qwen2.5-0.5B-Instruct` |

原运行记录省略了本机路径和加载日志。进度条、BERT 未使用参数和关闭采样后的提示没有中断当次运行。表格和文本保留了当时的预测，图表由这些结果重新绘制。
