"""在本地解释器执行 Notebook 的每个代码单元，保留实际输出和 PNG。"""

from pathlib import Path
import re
import io
import os
import contextlib
import base64
import nbformat as nb
from unittest.mock import patch
from .numeric import sample, matrix, logistic, filters
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]


def notebook():
    import IPython.display

    source = (ROOT / "analysis/report.py").read_text(encoding="utf8")
    doc = nb.v4.new_notebook(
        metadata={
            "kernelspec": {
                "name": "python3",
                "display_name": "Python 3",
                "language": "python",
            }
        }
    )
    env = {}
    n = 0
    for part in re.split(r"^# %%", source, flags=re.M)[1:]:
        if part.startswith(" md"):
            md = "\n".join(
                line.removeprefix("#").lstrip() for line in part.splitlines()[1:]
            ).strip()
            doc.cells.append(
                nb.v4.new_markdown_cell(("# " if not doc.cells else "## ") + md)
            )
            continue
        n += 1
        cell = nb.v4.new_code_cell(part.strip(), execution_count=n)
        log = io.StringIO()

        def flush():
            if log.tell():
                cell.outputs.append(
                    nb.v4.new_output("stream", name="stdout", text=log.getvalue())
                )
                log.seek(0)
                log.truncate()

        def show(image):
            flush()
            cell.outputs.append(
                nb.v4.new_output(
                    "display_data",
                    data={
                        "image/png": base64.b64encode(image.data).decode(),
                        "text/plain": "分析图表",
                    },
                    metadata={"image/png": {"width": 860}},
                )
            )

        with (
            contextlib.redirect_stdout(log),
            patch.object(IPython.display, "display", show),
        ):
            exec(cell.source, env)
        flush()
        doc.cells.append(cell)
    nb.validate(doc)
    nb.write(doc, ROOT / "FZU_Analysis.ipynb")


def run():
    os.chdir(ROOT)
    notebook()
    out = ROOT / "results"
    center, m, maximum, pos = matrix()
    a, b, d, mins, ids = sample()
    np.savetxt(out / "distance.csv", d, delimiter=",", fmt="%.6f")
    np.savetxt(out / "matrix.csv", m, delimiter=",", fmt="%.1f")
    (out / "numpy.txt").write_text(
        f"中心子矩阵\n{center}\n缩放后最大值 {maximum}，零基索引 {tuple(map(int, pos))}\nA\n{a}\nB\n{b}\n距离矩阵\n{d.round(3)}\n各行最近距离 {mins.round(3)}\n距离小于 20 的 B 点索引 {ids}\n",
        encoding="utf8",
    )
    x = np.linspace(-8, 8, 501)
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.7), layout="constrained")
    for ax, title, kw, label in zip(
        axes,
        ["L 控制上限", "k 控制陡峭程度", "x0 控制中点位置"],
        [dict(L=2), dict(k=2), dict(x0=2)],
        ["L = 2", "k = 2", "x0 = 2"],
    ):
        ax.plot(x, logistic(x), lw=2.5, label="标准曲线", color="#285a91")
        ax.plot(x, logistic(x, **kw), lw=2, ls="--", label=label, color="#d57439")
        ax.set_title(title, loc="left")
        ax.set_xlabel("x")
        ax.grid(alpha=0.15)
        ax.legend(frameon=False, loc="upper left")
    axes[0].set_ylabel("f(x)")
    fig.savefig(out / "logistic.png", dpi=160, bbox_inches="tight")
    plt.close(fig)
    fig, axes = plt.subplots(2, 3, figsize=(11, 5.7), layout="constrained")
    raw, retro, sat, enh, border = filters()
    for ax, img, title in zip(
        axes.flat,
        [raw, retro, sat, enh, border, border[:, :40]],
        [
            "原始 RGB",
            "复古色",
            "增强灰度图饱和度",
            "复古色增强 1.5 倍",
            "左右各 20 像素渐变",
            "左侧前 40 列放大",
        ],
    ):
        ax.imshow(np.rint(img).astype("uint8"), aspect="auto", interpolation="nearest")
        ax.set_title(title, loc="left")
        ax.axis("off")
    fig.savefig(out / "filters.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("已生成 Notebook、统计表与图像。")


if __name__ == "__main__":
    run()
