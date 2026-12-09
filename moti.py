import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

# ================= 字体与排版设置 (适配 IEEE 单栏) =================
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] =  ['Times New Roman']
plt.rcParams['font.size'] = 8
plt.rcParams['axes.titlesize'] = 8
plt.rcParams['axes.labelsize'] = 8
plt.rcParams['xtick.labelsize'] = 8
plt.rcParams['ytick.labelsize'] = 8

# ================= 数据准备 =================
gpu_nums = [1, 2, 3, 4, 5, 6, 7, 8]
total_bandwidth = [24.3,24.5,30.3,35.1,42.7,50.2,57.8,65.8]
achieve_rate = [75.9,38.3,31.6,27.4,26.7,26.1,25.8,25.7]

# ================= 颜色提取 (紫色已加深) =================
colors_9 = [
    "#3182BD", "#D95F02", "#5A189A", "#4DAFAF",   # 第三个改为深靛蓝
    "#8DC63F", "#FEE066", "#E84A48", "#7B68EE", "#CCCCCC"  # 折线颜色也调深一点
]
bar_colors = colors_9[:7]

# ================= 画图设置 =================
fig, ax1 = plt.subplots(figsize=(3.3, 1.18), constrained_layout=False)
fig.subplots_adjust(left=0.10, right=0.90, bottom=0.25, top=0.90)

# ---------- 1. 左轴：柱状图 (总带宽) ----------
bars = ax1.bar(gpu_nums, total_bandwidth, color=bar_colors, width=0.6, 
               edgecolor='black', linewidth=0.5, zorder=2, alpha=0.9)

ax1.set_xlabel("Number of GPUs Writing in Parallel", fontweight='normal', fontsize=7.5)
ax1.set_ylabel("Aggregated BW (GB/s)", color='black', fontweight='normal')
ax1.set_xticks(gpu_nums)
ax1.set_ylim(0, 75)
ax1.grid(axis='y', linestyle='--', alpha=0.5, color=colors_9[8], zorder=1)

ax1.spines['top'].set_visible(False)
ax1.spines['right'].set_visible(False)
ax1.spines['left'].set_linewidth(0.8)
ax1.spines['bottom'].set_linewidth(0.8)

# ---------- 2. 右轴：折线图 (达成率) ----------
ax2 = ax1.twinx()
line = ax2.plot(gpu_nums, achieve_rate, color=colors_9[7], marker='o', 
                markersize=4, linewidth=1.5, zorder=3)

ax2.set_ylabel("PCIe BW Utilization (%)", color=colors_9[7], fontweight='normal')
ax2.tick_params(axis='y', colors=colors_9[7])
ax2.set_ylim(0, 110)

ax2.spines['top'].set_visible(False)
ax2.spines['left'].set_visible(False)
ax2.spines['bottom'].set_visible(False)
ax2.spines['right'].set_linewidth(0.8)
ax2.spines['right'].set_color(colors_9[7])

# ---------- 3. 数据标签:仅折线标注百分比,数字上方隔一个行间距(5pt = 数字本身高度) ----------
for i, v2 in enumerate(achieve_rate):
    ax2.annotate(f"{v2:.0f}%", (gpu_nums[i], v2),
                 xytext=(0, 5), textcoords='offset points',
                 ha='center', va='bottom', fontsize=5,
                 color=colors_9[7], fontweight='normal')

# ---------- 4. 顶部统一图例 ----------
legend_elements = [
    Patch(facecolor='#888888', edgecolor='black', alpha=0.9, label='Total BW (Bar)'),
    Line2D([0], [0], color=colors_9[7], marker='o', markersize=4, linewidth=1.5, label='PCIe BW Utilization (Line)')
]

ax1.legend(handles=legend_elements, loc='lower center', bbox_to_anchor=(0.5, 1.02), 
           ncol=2, fontsize=7.2, frameon=False, handlelength=1.5, 
           columnspacing=1.3, borderaxespad=0)

plt.savefig("moti.pdf", dpi=300, bbox_inches='tight')
plt.show()