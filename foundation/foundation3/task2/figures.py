"""Rebuild the three charts from the saved notebook without loading any model."""
from pathlib import Path
import html
import json
import re
import textwrap

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parent
PAPER, INK, MUTED, LINE = "#FBF9F5", "#303F47", "#556870", "#DEDCD5"
BLUE, SAGE, ROSE = "#506F89", "#65877B", "#B56869"
FONTS = ["PingFang SC", "Heiti TC", "Microsoft YaHei", "Noto Sans CJK SC",
         "Noto Sans CJK JP", "Source Han Sans SC", "SimHei", "Arial Unicode MS"]
FONT = next((f for f in FONTS if f in {x.name for x in font_manager.fontManager.ttflist}), "sans-serif")


def page(number, tag, title, subtitle, note, model):
    fig = plt.figure(figsize=(14, 8.4), facecolor=PAPER)
    fig.text(.055, .932, "FOUNDATION  03     /     " + tag, color=SAGE, size=11, weight="bold")
    fig.text(.945, .932, f"0{number}    /    03", color=MUTED, ha="right")
    fig.text(.053, .853, title, size=27, weight="bold")
    fig.text(.055, .805, subtitle, size=13, color=MUTED)
    for y in (.77, .1):
        fig.add_artist(plt.Line2D([.055, .945], [y, y], transform=fig.transFigure, color=LINE))
    fig.text(.055, .046, note, size=12)
    fig.text(.945, .046, model, ha="right", size=10, color=MUTED)
    return fig


def classification(rows):
    change = rows[0][2] - rows[0][1]
    fig = page(1, "ZERO-SHOT CLASSIFICATION", "“就在今天！”说的是赢了，还是输了？",
               "同一个分类器、同一组候选标签。第二次只在配文前加上比赛结果。",
               f"“{rows[0][0]}”的相对得分变化为 {change:+.2f} 个百分点。分数只在这四个候选标签之间比较。",
               "mDeBERTa-v3-base")
    for x, color, desc in [(.17, BLUE, "就在今天！"), (.46, SAGE, "BLG 夺冠了！就在今天！")]:
        fig.text(x, .699, "●", color=color, size=16)
        fig.text(x+.026, .7, desc, size=14)
    ax = fig.add_axes([.17,.203,.75,.45], facecolor=PAPER)
    ax.set_xlim(0,100)
    ax.set_ylim(-.55,3.55)
    ax.set_axisbelow(True)
    ax.set_xticks(range(0,101,20),[f"{x}%" for x in range(0,101,20)])
    ax.set_yticks([3,2,1,0],[r[0] for r in rows], fontsize=15)
    ax.grid(axis="x", color=LINE, lw=.8)
    ax.tick_params(length=0, pad=12)
    ax.tick_params(axis="x", colors=MUTED)
    for edge in ax.spines.values():
        edge.set_visible(False)
    for i, (_, before, after) in enumerate(rows):
        for shift, score, color in [(.155,before,BLUE),(-.155,after,SAGE)]:
            y = 3-i+shift
            ax.barh(y,score,height=.215,color=color)
            inside = score>91
            ax.text(score+(-1 if inside else 1), y, f"{score:.2f}%", va="center",
                    ha="right" if inside else "left",size=12,color=PAPER if inside else INK)
    return fig


def completion(columns):
    fig = page(2,"MASKED LANGUAGE MODEL","换一个形容词，衣服会变成什么颜色？",
               "西二实验室的学长今天穿了一件 [MASK] 色的衣服，看起来非常……",
               "每列只列出得分最高的五个字。条长使用相同刻度，豆沙色标出“红”在不同句子中的位置。",
               "BERT-base-chinese")
    for i,(word,entries) in enumerate(columns.items()):
        left = .055+i*.308
        fig.text(left,.682,word,size=19,weight="bold")
        ax = fig.add_axes([left+.032,.207,.238,.425],facecolor=PAPER)
        ax.set_xlim(0,70)
        ax.set_ylim(-.52,4.52)
        ax.set_xticks([0,20,40,60],["0%","20%","40%","60%"])
        ax.set_yticks([])
        ax.tick_params(axis="x",length=0,pad=10,colors=MUTED)
        ax.set_axisbelow(True)
        ax.grid(axis="x",color=LINE,lw=.7)
        for s in ax.spines.values():
            s.set_visible(False)
        for j,(token,score) in enumerate(entries):
            color = ROSE if token=="红" else BLUE
            ax.text(-4,4-j,token,va="center",ha="right",size=15,color=color,weight="bold")
            ax.barh(4-j,score,height=.36,color=color)
            ax.text(score+1.4,4-j,f"{score:.2f}%",size=11.5,va="center")
    return fig


def generation(live, raw):
    try:
        obj = json.loads(raw)
        valid = isinstance(obj,dict) and set(obj)=={"emotion","reason"} and all(
            isinstance(v,str) and v.strip() for v in obj.values())
        verdict = "字段校验通过" if valid else "字段校验失败"
    except ValueError:
        verdict = "首字符无法解析，字段检查未执行"
    fig = page(3,"INSTRUCTION FOLLOWING","同一个问题，两种输出要求",
               "BLG 夺冠了，我配图发了一句「就在今天！」。请描述这条动态的情绪。",
               "先用 json.loads 解析，再检查 emotion、reason 两个字段是否都是非空字符串。",
               "Qwen2.5-0.5B-Instruct")
    for y,title in [(.68,"系统指令"),(.49,"模型原文"),(.263,"检查方法")]:
        fig.text(.055,y,title,size=14,color=MUTED)
    for x,c,role,task,answer,criterion,judgement in [
        (.214,BLUE,"电竞解说员","用激动的解说语气回答一句话",live,"阅读语气和表达","列举三个情绪词，解说语气较弱"),
        (.582,SAGE,"结构化输出","只返回含两个指定字段的 JSON 对象",raw,"检查语法和字段",verdict)]:
        fig.text(x,.68,role,size=20,color=c,weight="bold")
        fig.text(x,.625,task,size=13,color=MUTED)
        fig.add_artist(plt.Line2D([x,x+.344],[.575,.575],transform=fig.transFigure,color=LINE))
        fig.text(x,.49,textwrap.fill(answer,30),size=15,va="top")
        fig.add_artist(plt.Line2D([x,x+.344],[.33,.33],transform=fig.transFigure,color=LINE))
        fig.text(x,.263,criterion,size=14)
        fig.text(x,.195,judgement,size=13,color=ROSE if "未执行" in judgement else c)
    return fig


def save(draw, name, *args):
    with mpl.rc_context({"font.family": FONT,"text.color": INK,"ytick.color":INK,
                         "font.size":11,"axes.unicode_minus":False}):
        fig = draw(*args)
        path = ROOT / name
        fig.savefig(path, dpi=200)
        plt.close(fig)
        return path


def table(cell):
    markup = next("".join(o["data"]["text/html"]) for o in cell["outputs"]
                  if "text/html" in o.get("data",{}))
    rows = re.findall(r"<tr[^>]*>(.*?)</tr>",markup,re.S)
    return [[html.unescape(s).strip() for s in re.findall(r"<td[^>]*>(.*?)</td>",row,re.S)]
            for row in rows if "<td" in row]


def rebuild():
    cells = json.loads((ROOT/"AI_Experiments.ipynb").read_text(encoding="utf8"))["cells"]
    scores = table(cells[6])
    labels = ["夺冠狂喜","赛前立旗","败后破防","淡定围观"]
    rows = [(tag,float(r[0].strip("%")),float(r[1].strip("%")))
            for tag,r in zip(labels,scores,strict=True)]
    top = table(cells[10])
    columns = {word:[(r[i].split()[0],float(r[i].split()[1].strip("%"))) for r in top]
               for i,word in enumerate(["帅气","喜庆","庄重"])}
    replies = "".join("".join(o.get("text",[])) for o in cells[15]["outputs"])
    live, raw = re.findall(r"^模型回复 (.*)$",replies,re.M)
    save(classification,"blg_scores.png",rows)
    save(completion,"bert_colors.png",columns)
    save(generation,"qwen_format.png",live,raw)


if __name__ == "__main__":
    rebuild()
