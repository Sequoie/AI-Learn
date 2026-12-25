"""运行 python -m analysis.build 重建四组图表与数值文件。"""
from pathlib import Path
import numpy as np
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle
from matplotlib.backends.backend_pdf import PdfPages
from .numeric import logistic, matrix, sample, filters

OUT = Path(__file__).resolve().parents[1] / "results"
OUT.mkdir(exist_ok=True)
font = next((f for f in ["PingFang SC","Heiti TC","Microsoft YaHei","Noto Sans CJK SC",
                         "Noto Sans CJK JP","Source Han Sans SC","SimHei","Arial Unicode MS"]
             if f in fm.get_font_names()), "sans-serif")
ink, muted, paper, line = "#303F47", "#556870", "#FBF9F5", "#DEDCD5"
blue, rose, sage, ochre = "#506F89", "#B56869", "#65877B", "#AE8052"
mpl.rcParams.update({"font.family":font, "axes.unicode_minus":False,"font.size":11,
                     "axes.spines.top":False,"axes.spines.right":False,"axes.edgecolor":line,
                     "text.color":ink,"xtick.color":muted,"ytick.color":muted,
                     "axes.facecolor":paper, "figure.facecolor":paper,"pdf.fonttype":42})
ramp = LinearSegmentedColormap.from_list("mist",["#F5F0E8","#CFDDD3","#9DB9B9","#55768D"])

def page(num, tag, title, note):
    f = plt.figure(figsize=(14,8.4))
    f.text(.055,.932,"FOUNDATION  02     /     "+tag,fontsize=11,color=sage,weight="bold")
    f.text(.943,.932,f"0{num}    /    04",ha="right",color=muted)
    f.text(.053,.853,title,fontsize=27,weight="bold")
    f.text(.055,.805,note,fontsize=13,color=muted)
    f.add_artist(plt.Line2D([.055,.945],[.77,.77],transform=f.transFigure,color=line))
    return f

def foot(f, text):
    f.add_artist(plt.Line2D([.055,.945],[.10,.10],transform=f.transFigure,color=line))
    f.text(.055,.046,text,fontsize=12,color=ink)
    f.text(.945,.046,"NUMPY   /   MATPLOTLIB",ha="right",color=muted,fontsize=10)

def curves():
    f=page(1,"LOGISTIC","Logistic 曲线的三个参数",
           "标准曲线取 L = 1、k = 1、$x_0$ = 0。每幅图只调整一个参数，蓝线始终表示标准曲线。")
    x=np.linspace(-8,8,801)
    for i,(name,desc,key,vals) in enumerate([
        ("L    饱和值","L 越大，曲线的上限越高。","L",[.5,1,2]),
        ("k    增长速率","k 为正时，值越大，中段越陡。","k",[.5,1,2]),
        ("$x_0$    中点位置","$x_0$ 增大，整条曲线向右平移。","x0",[-2,0,2])]):
        left=.064+i*.304
        f.text(left,.70,name,fontsize=17,weight="bold")
        f.text(left,.652,desc,fontsize=12,color=muted)
        ax=f.add_axes([left+.024,.255,.238,.337])
        ax.set(xlim=(-8,8),ylim=(0,2.1 if i==0 else 1.05),xticks=[-8,-4,0,4,8],
               yticks=np.linspace(0,2 if i==0 else 1,5))
        ax.grid(color=line,lw=.7,alpha=.8)
        ax.tick_params(length=0,pad=6, labelsize=10)
        ax.set_xlabel("x",color=muted,labelpad=2)
        ax.text(-.06,1.04,"f(x)",transform=ax.transAxes,fontsize=10,color=muted)
        for v,c,style in zip(vals,[sage,blue,rose],["--","-","-."]):
            args={key:v}
            ax.plot(x,logistic(x,**args),color=c,ls=style,lw=2.5,label=f"{['L','k','$x_0$'][i]} = {v}")
            mid=args.get("x0",0)
            ax.scatter(mid,logistic(mid,**args),s=34,color=c,edgecolors=paper,zorder=4)
        ax.legend(loc="upper center",bbox_to_anchor=(.5,-.27),ncol=3,fontsize=10,
                  handlelength=1.6,handletextpad=.4,columnspacing=1,frameon=False)
    foot(f,"圆点标出曲线中点 ($x_0$, L/2)。标准曲线经过 (0, 0.5)，在中点的斜率为 0.25。")
    return f

def grid(ax,values,scale,fmt,labels=None):
    h,w=values.shape
    ax.imshow(values,cmap=ramp,vmin=0,vmax=scale,aspect="auto",interpolation="nearest")
    ax.set_xticks(range(w),labels[0] if labels else range(w))
    ax.set_yticks(range(h),labels[1] if labels else range(h))
    ax.xaxis.tick_top()
    ax.set_xticks(np.arange(w+1)-.5,minor=True)
    ax.set_yticks(np.arange(h+1)-.5,minor=True)
    ax.grid(which="minor",color=paper,lw=1.6)
    ax.tick_params(which="both",length=0,pad=5,labelsize=10)
    for s in ax.spines.values():
        s.set_visible(False)
    # 仅标注格内数字，数值运算均在 numeric.py 向量化完成。
    for (y,x),v in np.ndenumerate(values):
        ax.text(x,y,format(v,fmt),ha="center",va="center",fontsize=10 if w==10 else 11,
                color="white" if v>scale*.82 else ink)

def matrices():
    center,m,maximum,pos=matrix()
    before=np.arange(100).reshape(10,10)
    f=page(2,"ARRAY OPERATIONS","从中心切片到原地缩放",
           "先复制中心 4 × 4 子矩阵，再把大于 75 的值置零。将数组转为浮点型后，原地乘以 0.8。")
    for x,arr,title in [(.087,before,"原始矩阵  ·  0 至 99"),(.56,m,"处理结果  ·  最大值 60")]:
        f.text(x,.694,title,fontsize=16,weight="bold")
        ax=f.add_axes([x,.145,.30,.50])
        grid(ax,arr,99 if arr is before else 60,"d" if arr is before else ".1f")
        if arr is before:
            ax.add_patch(Rectangle((2.5,2.5),4,4,fill=False,ec=rose,lw=2.6))
        else:
            ax.add_patch(Rectangle((pos[1]-.47,pos[0]-.47),.94,.94,fill=False,ec=rose,lw=2.6))
    foot(f,f"左框取第 3 至 6 行和列（从 0 开始）。右框对应原值 75，缩放后为 {maximum:g}，索引为 ({pos[0]}, {pos[1]})。两图分别按各自范围着色。")
    np.savetxt(OUT/"matrix.csv",m,delimiter=",",fmt="%.1f")
    return f

def neighbors():
    a,b,d,mins,ids=sample()
    f=page(3,"BROADCASTING","哪些 B 点距离 A 组不足 20？",
           "用广播将两组坐标相减，得到 5 × 8 × 2 的坐标差。沿最后一维计算欧氏距离，得到 40 个点对的距离。")
    f.text(.072,.697,"点的位置与最近邻",fontsize=16,weight="bold")
    f.text(.474,.697,"距离矩阵",fontsize=16,weight="bold")
    ax=f.add_axes([.078,.18,.279,.465])
    ax.set(xlim=(-6,106),ylim=(-6,106),xticks=range(0,101,20),yticks=range(0,101,20))
    ax.grid(color=line,lw=.65)
    ax.set_axisbelow(True)
    ax.tick_params(length=0,pad=5)
    nearest=b[d.argmin(axis=1)]
    ax.plot(np.stack([a[:,0],nearest[:,0]]),np.stack([a[:,1],nearest[:,1]]),
            lw=1.5,ls="--",color="#A8ABA5",zorder=1)
    ax.scatter(*a.T,color=blue,s=68,zorder=3)
    ax.scatter(*b.T,color=sage,s=48,marker="s",zorder=3)
    ax.scatter(*b[ids].T,facecolors="none",edgecolors=rose,s=185,lw=2,zorder=4)
    for i,p in enumerate(a):
        ax.annotate(f"A{i}",p,(5,7),textcoords="offset points",color=blue,weight="bold",fontsize=10)
    for i,p in enumerate(b):
        if i==4: continue
        offset={0:(-26,8),2:(9,-16),3:(-34,8),5:(-24,5),7:(6,7)}.get(i,(6,6))
        ax.annotate("B3 / B4" if i==3 else f"B{i}",p,offset,textcoords="offset points",color="#45695E",fontsize=10)
    ax=f.add_axes([.475,.295,.465,.314])
    grid(ax,d,100,".1f",([f"B{i}" for i in range(8)],[f"A{i}" for i in range(5)]))
    for j,i in enumerate(d.argmin(axis=1)):
        ax.add_patch(Rectangle((i-.48,j-.48),.96,.96,fill=False,ec=rose if mins[j]<20 else blue,lw=2))
    f.text(.475,.226,"方框标出每行最短距离，玫瑰色表示距离小于 20。",color=muted)
    f.text(.475,.165,"满足条件的列    "+"   ·   ".join(f"B{i}" for i in ids),fontsize=15,color=rose,weight="bold")
    foot(f,"虚线连接每个 A 点和最近的 B 点。随机种子为 2026，B3 与 B4 均位于 (96, 7)，因此两列距离相同。")
    np.savetxt(OUT/"distance.csv",d,delimiter=",",fmt="%.6f")
    center,m,v,pos=matrix()
    (OUT/"numpy.txt").write_text(f"中心子矩阵\n{center}\n最大值 {v}，索引 {tuple(map(int,pos))}\nA\n{a}\nB\n{b}\n距离矩阵\n{d.round(3)}\n最近距离 {mins.round(3)}\n距离小于 20 的 B 点索引 {ids}\n",encoding="utf-8")
    return f

def images():
    raw,retro,sat,enh,border=filters()
    f=page(4,"IMAGE ARRAYS","同一张灰度图，四种像素变换",
           "随机生成 200 × 300 个灰度值，复制到 R、G、B 三个通道。下图使用原始计算结果，饱和度因子为 1.5。")
    titles=["原始 RGB","灰度图增强饱和度","左右各 20 像素渐变","复古色滤镜","复古色增强饱和度","左右边缘局部放大"]
    # 左右边缘各取 30 列，保持局部像素比例。
    detail=np.concatenate([border[80:120,:30],border[80:120,-30:]],axis=1)
    for i,img in enumerate([raw,sat,border,retro,enh,detail]):
        x=.095+.30*(i%3)
        y=.465 if i<3 else .14
        f.text(x,y+.248,titles[i],fontsize=13,weight="bold")
        ax=f.add_axes([x,y,.208,.2311])
        ax.imshow(np.rint(img).astype(np.uint8),interpolation="nearest")
        if i==5:
            ax.axvline(29.5,color=paper,lw=3)
        ax.axis("off")
    foot(f,"灰度图的三个通道相等，增强饱和度后像素值不变。复古滤镜拉开了通道差异，增强后暖色更明显。")
    return f

def run():
    with PdfPages(OUT/"Foundation2_Morandi.pdf") as pdf:
        for name,draw in [("logistic",curves),("matrix",matrices),("distance",neighbors),("filters",images)]:
            fig=draw()
            fig.savefig(OUT/f"{name}.png",dpi=200)
            pdf.savefig(fig,dpi=200)
            plt.close(fig)

if __name__=="__main__":
    run()
