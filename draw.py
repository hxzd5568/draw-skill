import matplotlib.pyplot as plt
import numpy as np
from collections import OrderedDict

# ---------- 读取 tsv ----------
rows = []
with open("load_time_data.tsv", encoding="utf-8") as f:
    f.readline()  # header
    for line in f:
        line = line.rstrip("\n")
        if not line.strip():
            continue
        model, zero, config, s0, s1, total = line.split("\t")
        rows.append((model, zero, config, float(s0), float(s1), float(total)))

# 按出现顺序组织 group
groups = OrderedDict()  # (model, zero) -> list of (config, s0, s1, total)
for model, zero, config, s0, s1, total in rows:
    groups.setdefault((model, zero), []).append((config, s0, s1, total))

config_order = [
    "async_load (torch) == 0",
    "async_load (datastates) == 0",
    "async_load (datastates) == 1",
    "async_load (compcheck) == 1",
    "async_load + hot == 1",
    "async_load + hot (non compress) == 1",
]
short_labels = ["torch\nsync", "ds\nsync", "ds\nasync", "cc\nasync", "hot\nasync", "hot(nc)\nasync"]

n_groups = len(groups)
n_cfg = len(config_order)

# 颜色：stage0 / stage1
C0, C1 = "#4C72B0", "#DD8452"

fig, ax = plt.subplots(figsize=(16, 6))
group_width = 0.8
bar_w = group_width / n_cfg

x_centers = np.arange(n_groups)
max_total = 0.0

for gi, ((model, zero), items) in enumerate(groups.items()):
    d = {c: (s0, s1, t) for c, s0, s1, t in items}
    for ci, cfg in enumerate(config_order):
        if cfg not in d:
            continue
        s0, s1, t = d[cfg]
        x = x_centers[gi] - group_width/2 + bar_w*(ci + 0.5)
        ax.bar(x, s0, bar_w, color=C0,
               edgecolor="white", linewidth=0.4)
        ax.bar(x, s1, bar_w, bottom=s0, color=C1,
               edgecolor="white", linewidth=0.4)
        if t > 0:
            max_total = max(max_total, t)
            ax.text(x, t + max_total*0.01, f"{t:.2f}", ha="center",
                    va="bottom", fontsize=6.5, rotation=90)

# x 轴：组标签
ax.set_xticks(x_centers)
ax.set_xticklabels([f"{m}\n{z}" for (m, z) in groups.keys()], fontsize=10)

# 组内配置说明（图例）
from matplotlib.patches import Patch
legend_elems = [
    Patch(facecolor=C0, label="stage0 (rank-local)"),
    Patch(facecolor=C1, label="stage1 (rest / wait)"),
]
for i, lab in enumerate(short_labels):
    legend_elems.append(Patch(facecolor="white", edgecolor="gray",
                              label=f"bar {i+1}: {lab.replace(chr(10),' ')}"))
ax.legend(handles=legend_elems, fontsize=7, ncol=2, loc="upper right")

ax.set_ylabel("Load time (s)")
ax.set_title("Checkpoint Load Time: 3 models × 2 zero modes, stage0+stage1 stacked")
ax.grid(axis="y", linestyle="--", alpha=0.35)

plt.tight_layout()
plt.savefig("load_time_6groups.png", dpi=220)
plt.show()