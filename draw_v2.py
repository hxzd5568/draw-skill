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

# ---------- 读取 tsv ----------
rows = []
# 模拟读取，请确保你有 load_time_data.tsv 文件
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

# 按出现顺序组织 group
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

# ---------- 颜色设置：提取自图片 ----------
hex_colors = ["#9eaad1", "#f59790", "#dacfe5", "#f5dbb6", "#cde2e8", "#c8d4e9"]

# ================= 画图设置 =================
# 宽 7.16 英寸 (IEEE 双栏), 高 2.2 英寸 (宽高比 ~3.25:1)
fig, axes = plt.subplots(2, 3, figsize=(7.16, 2.2), constrained_layout=False)
fig.subplots_adjust(left=0.08, right=0.98, bottom=0.22, top=0.88, wspace=0.4, hspace=0.6)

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
        
        # Stage 0 颜色
        c = hex_colors[ci]
        ax.bar(x, s0, bar_w, color=c, edgecolor="white", linewidth=0.3)
        
        # Stage 1 加深颜色
        rgb = mcolors.hex2color(c)
        c_dark = tuple([max(0, val * 0.85) for val in rgb]) 
        ax.bar(x, s1, bar_w, bottom=s0, color=c_dark, edgecolor="white", linewidth=0.3)
        
        # 数值标签 (在窄小空间内稍微调小字体)
        if t > 0:
            max_total = max(max_total, t)
            ax.text(x, t + max_total*0.02, f"{t:.2f}", ha="center",
                    va="bottom", fontsize=5.5, rotation=90)

    # 独立横纵坐标与格式
    ax.set_xticks([0])
    ax.set_xticklabels([group_labels[idx]], fontsize=7, fontweight='bold')
    ax.tick_params(axis='x', length=0, pad=2)
    
    # 独立 Y 轴
    ax.set_ylim(0, max_total * 1.3 if max_total > 0 else 1)
    # 只在最左侧子图显示 Y 轴标签，节省横向空间，但每个子图有独立刻度
    if idx % 3 == 0:
        ax.set_ylabel("Load time (s)", fontsize=7.5)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    # 缩小刻度线
    ax.tick_params(axis='y', length=2, pad=1)

# ================= 统一图例 (底部) =================
legend_elems = []
for i, lab in enumerate(short_labels):
    legend_elems.append(Patch(facecolor=hex_colors[i], edgecolor="gray", linewidth=0.3,
                              label=f"bar {i+1}: {lab.replace(chr(10),' ')}"))

# 将图例放置在底部，分 3 列排布，适应窄宽比例
fig.legend(handles=legend_elems, loc="lower center", ncol=3, 
           bbox_to_anchor=(0.5, 0.01), fontsize=6.5, frameon=False, columnspacing=1.2)

# 调整子图间距，为顶部标题和底部图例留出空间
plt.subplots_adjust(top=0.90, bottom=0.25) # 进一步微调

plt.savefig("load_time_subplots_ieee.png", dpi=300, bbox_inches='tight')
plt.show()