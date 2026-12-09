import matplotlib.pyplot as plt
import numpy as np
from collections import OrderedDict
from matplotlib.patches import Patch
import matplotlib.colors as mcolors

# ================= 字体与排版设置 (适配 IEEE 单行极窄尺寸) =================
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'Helvetica', 'DejaVu Sans']
plt.rcParams['font.size'] = 7
plt.rcParams['axes.titlesize'] = 7.5
plt.rcParams['axes.labelsize'] = 7
plt.rcParams['xtick.labelsize'] = 6.5
plt.rcParams['ytick.labelsize'] = 6
plt.rcParams['legend.fontsize'] = 6
plt.rcParams['hatch.linewidth'] = 0.4 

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

# 按出现顺序组织 group
groups = OrderedDict()
for model, zero, config, s0, s1, total in rows:
    groups.setdefault((model, zero), []).append((config, s0, s1, total))

# ================= 配置项精简 =================
config_order = [
    "async_load (torch) == 0",
    "async_load (datastates) == 0",
    "async_load (datastates) == 1",
    "async_load + hot (non compress) == 1",
]
# 为了在窄子图中不重叠，X轴标签使用极简缩写（若数据组真的多达7组，必须用缩写）
short_labels_x_axis = ["torch", "ds_sync", "ds_async", "hot+async\n(ours)"]
# 图例使用的名称
legend_labels = ["torch sync", "ds sync", "ds async", "hot + async (ours)"]

# ---------- 颜色与条纹设置 ----------
hex_colors = ["#9eaad1", "#f59790", "#dacfe5", "#f5dbb6"]
hatch_patterns = ['//', '\\\\', '||', '++']

bar_styles = []
for c in hex_colors:
    rgb = mcolors.hex2color(c)
    c_dark = tuple([max(0, val * 0.8) for val in rgb]) 
    bar_styles.append((c, c_dark))

# ================= 画图设置：1行7列 =================
# 宽度 7.16 (IEEE双栏), 高度 1.45 (为了给图例留空间，高度压到极限)
n_groups = len(groups)
fig, axes = plt.subplots(1, n_groups, figsize=(7.16, 1.5), constrained_layout=False)

# 如果只有一组数据，axes 不是数组，需要转换
if n_groups == 1:
    axes = [axes]

# 底部留出 0.32 的空间给单行图例
fig.subplots_adjust(left=0.07, right=0.99, bottom=0.32, top=0.88, wspace=0.35)

group_labels = [f"{m}\n{z}" for (m, z) in groups.keys()]
n_cfg = len(config_order)
bar_w = 0.8 / n_cfg
x_centers = np.arange(1) 

for idx, ax in enumerate(axes):
    if idx >= n_groups:
        break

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
        
        # Stage 0
        ax.bar(x, s0, bar_w, color=c_base, edgecolor=c_edge, linewidth=0.3, hatch=hatch)
        # Stage 1
        ax.bar(x, s1, bar_w, bottom=s0, color=c_edge, edgecolor="white", linewidth=0.3)
        
        # 数值标签 (为了不拥挤，只显示大数值或仅保留一位小数)
        if t > 0:
            max_total = max(max_total, t)
            ax.text(x, t + max_total*0.02, f"{t:.1f}", ha="center",
                    va="bottom", fontsize=5, rotation=90)

    # 坐标轴格式
    ax.set_xticks([0])
    ax.set_xticklabels([group_labels[idx]], fontsize=6, fontweight='bold')
    ax.tick_params(axis='x', length=0, pad=1)
    ax.set_ylim(0, max_total * 1.3 if max_total > 0 else 1)
    
    # 只在第一个子图显示 Y 轴标签
    if idx == 0:
        ax.set_ylabel("Time (s)", fontsize=6.5)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.tick_params(axis='y', length=1, pad=1)

# ================= 统一图例 (单行 4 列) =================
legend_elems = []
for i, lab in enumerate(legend_labels):
    c_base, c_edge = bar_styles[i]
    hatch = hatch_patterns[i]
    legend_elems.append(Patch(facecolor=c_base, edgecolor=c_edge, linewidth=0.4, 
                              hatch=hatch, label=lab))

# ncol=4 强制一行显示
fig.legend(handles=legend_elems, loc="lower center", ncol=4, 
           bbox_to_anchor=(0.5, 0.05), fontsize=5.8, frameon=False, columnspacing=1.0)

plt.savefig("load_time_7subplots_1row_ieee.pdf", dpi=300, bbox_inches='tight')
plt.show()