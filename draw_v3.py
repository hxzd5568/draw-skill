import matplotlib.pyplot as plt
import numpy as np
from collections import OrderedDict
from matplotlib.patches import Patch
import matplotlib.colors as mcolors

# ================= 字体与排版设置 (适配 IEEE 规范) =================
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'Helvetica', 'DejaVu Sans']
plt.rcParams['font.size'] = 8
plt.rcParams['axes.titlesize'] = 9
plt.rcParams['axes.labelsize'] = 8
plt.rcParams['xtick.labelsize'] = 7.5
plt.rcParams['ytick.labelsize'] = 7
plt.rcParams['legend.fontsize'] = 7
# 设置 Hatch 的线宽 (关键：线条太粗会盖住底色，太细打印看不清)
plt.rcParams['hatch.linewidth'] = 0.5 

# ---------- 读取 tsv ----------
rows = []
try:
    with open("load_time_data.tsv", encoding="utf-8") as f:
        f.readline()  # header
        for line in f:
            line = line.rstrip("\n")
            if not line.strip():
                continue
            model, zero, config, s0, s1, total = line.split("\t")
            rows.append((model, zero, config, float(s0), float(s1), float(total)))
except FileNotFoundError:
    print("未找到 load_time_data.tsv 文件，请确保该文件在当前目录下。")

groups = OrderedDict()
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

# ---------- 颜色与条纹设置 ----------
hex_colors = ["#9eaad1", "#f59790", "#dacfe5", "#f5dbb6", "#cde2e8", "#c8d4e9"]
# 6种不同的 Hatch 图案 (斜线、反斜线、竖线、横线、交叉网格、圆点)
hatch_patterns = ['//', '\\\\', '||', '--', '++', '..']

# 生成用于绘图的颜色和边框属性
bar_styles = []
for c in hex_colors:
    rgb = mcolors.hex2color(c)
    c_dark = tuple([max(0, val * 0.8) for val in rgb]) # 边框用加深的颜色
    bar_styles.append((c, c_dark))

# ================= 画图设置 =================
# 宽 7.16 英寸 (IEEE 双栏), 高 2.2 英寸 (宽高比 ~3.25:1)
fig, axes = plt.subplots(2, 3, figsize=(7.16, 2.2), constrained_layout=False)
axes = axes.flatten()

group_labels = [f"{m}\n{z}" for (m, z) in groups.keys()]
n_cfg = len(config_order)
bar_w = 0.8 / n_cfg
x_centers = np.arange(1) 

for idx, ax in enumerate(axes):
    if idx >= len(groups):
        ax.set_visible(False)
        continue

    group_key = list(groups.keys())[idx]
    items = groups[group_key]
    d = {c: (s0, s1, t) for c, s0, s1, t in items}
    
    max_total = 0.0

    for ci, cfg in enumerate(config_order):
        if cfg not in d:
            continue
        s0, s1, t = d[cfg]
        x = x_centers[0] - 0.4 + bar_w * (ci + 0.5)
        
        c_base, c_edge = bar_styles[ci]
        hatch = hatch_patterns[ci]
        
        # 1. 画 Stage 0：填充纯色 + 浅色条纹
        ax.bar(x, s0, bar_w, color=c_base, edgecolor=c_edge, linewidth=0.4, hatch=hatch)
        
        # 2. 画 Stage 1：填充深色 + 空白(无条纹)
        # 为了突出对比，Stage 1 我们仍然用深色纯色填充
        ax.bar(x, s1, bar_w, bottom=s0, color=c_edge, edgecolor="white", linewidth=0.4)
        
        # 数值标签
        if t > 0:
            max_total = max(max_total, t)
            ax.text(x, t + max_total*0.02, f"{t:.2f}", ha="center",
                    va="bottom", fontsize=5.5, rotation=90)

    # 坐标轴格式
    ax.set_xticks([0])
    ax.set_xticklabels([group_labels[idx]], fontsize=7, fontweight='bold')
    ax.tick_params(axis='x', length=0, pad=2)
    ax.set_ylim(0, max_total * 1.3 if max_total > 0 else 1)
    
    if idx % 3 == 0:
        ax.set_ylabel("Load time (s)", fontsize=7.5)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.tick_params(axis='y', length=2, pad=1)

# ================= 统一图例 (底部) =================
legend_elems = []
for i, lab in enumerate(short_labels):
    c_base, c_edge = bar_styles[i]
    hatch = hatch_patterns[i]
    # 图例色块也必须带上条纹，才能与图表对应
    legend_elems.append(Patch(facecolor=c_base, edgecolor=c_edge, linewidth=0.5, 
                              hatch=hatch,
                              label=f"bar {i+1}: {lab.replace(chr(10),' ')}"))

fig.legend(handles=legend_elems, loc="lower center", ncol=3, 
           bbox_to_anchor=(0.5, 0.01), fontsize=6.5, frameon=False, columnspacing=1.2)

plt.subplots_adjust(left=0.08, right=0.98, bottom=0.25, top=0.90, wspace=0.4, hspace=0.6)

plt.savefig("load_time_subplots_ieee_hatch.png", dpi=300, bbox_inches='tight')
plt.show()