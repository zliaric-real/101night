import sys, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.tri as mtri
from matplotlib.collections import LineCollection
sys.argv = ["x"]
src = open("s1_source_cv_cortex.py", encoding="utf-8").read()
src = src.split("norm = LogNorm")[0]   # 只取到绘图前的定义部分
ns = {"__file__": "s1_source_cv_cortex.py"}
exec(src, ns)
norm = __import__("matplotlib.colors", fromlist=["LogNorm"]).LogNorm(vmin=ns["VMIN"], vmax=ns["VMAX"])
cmap = plt.get_cmap("RdYlBu_r")

for hemi in ("lh", "rh"):
    v2d, fk, fvals, segs = ns["hemi_pieces"](hemi, "rel", "sigma", "lateral")
    colors = cmap(norm(fvals)); colors[~np.isfinite(fvals)] = (0.93, 0.93, 0.93, 1.0)
    fig, ax = plt.subplots(1, 2, figsize=(7, 3))
    tri = mtri.Triangulation(v2d[:, 0], v2d[:, 1], fk)
    ax[0].tripcolor(tri, facecolors=np.arange(len(fk)),
                    cmap=matplotlib.colors.ListedColormap(colors),
                    edgecolors="none", shading="flat")
    ax[0].set_title(hemi + " tripcolor")
    ax[0].set_aspect("equal"); ax[0].axis("off")
    # 直接用 PolyCollection 看形状
    from matplotlib.collections import PolyCollection
    polys = v2d[fk]
    ax[1].add_collection(PolyCollection(polys, facecolors=colors, edgecolors="none"))
    ax[1].set_title(hemi + " polys")
    ax[1].set_aspect("equal"); ax[1].axis("off")
    fig.savefig("diag_" + hemi + ".png", dpi=140, facecolor="white", bbox_inches="tight")
    plt.close(fig)
    print(hemi, "v2d u range", v2d[:, 0].min().round(1), v2d[:, 0].max().round(1),
          "v range", v2d[:, 1].min().round(1), v2d[:, 1].max().round(1),
          "nf", len(fk))
