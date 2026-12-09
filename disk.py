import matplotlib.pyplot as plt
import numpy as np

# ================= 字体与排版设置 (Times 衬线, 适配 IEEE 半栏) =================
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman', 'Times', 'DejaVu Serif']
plt.rcParams['mathtext.fontset'] = 'stix'
plt.rcParams['pdf.fonttype'] = 42
plt.rcParams['font.size'] = 8.5
plt.rcParams['axes.titlesize'] = 8
plt.rcParams['axes.labelsize'] = 7
plt.rcParams['xtick.labelsize'] = 6.5
plt.rcParams['ytick.labelsize'] = 6.5
plt.rcParams['legend.fontsize'] = 8
plt.rcParams['hatch.linewidth'] = 0.4

# ================= 颜色方案 (珊瑚粉 -> 青蓝 六色) =================
colors = {
    'coral_pink':   '#FF8A7A', # Single path
    'light_orange': '#FFB3A1', # Path relay
    'peach':        '#FFD6C7', # Adaptive path relay
    'water_blue':   '#A9D6E5', # 网格辅助线
    'cyan_blue':    '#5FB4C9', # Path relay
    'dark_teal':    '#2E7D8C', # Single path
}


colors = [
    '#F4B183', # TenonAgent (Orange)
    '#D9D9D9', # Eager (Grey)
    '#DCE6F1', # Static-2 (Lightest Blue)
    '#B8CCE4', # Static-4
    '#95B3D7', # Static-6
    '#4F81BD', # Static-8 (Darkest Blue)
    '#C6E0B4'  # Agent-level (Green)
]

# 2. 定义条纹 (Matplotlib 的 hatch 参数)
hatches = [
    '',    # TenonAgent
    '\\\\',# Eager
    'xx',  # Static-2
    '..',  # Static-4
    '---', # Static-6
    '++',  # Static-8
    'oo'   # Agent-level
]
# ================= 数据准备 =================
# 5090 数据
x_5090_labels = ['5GB', '10GB', '20GB']
single_5090 = [30.692, 68.54, 138.665]
relay_5090 = [12.351, 37.172, 53.502]
adaptive_5090 = [9.041, 13.924, 26.614]

# A800 数据 (仍保持单点数据)
single_a800 = 110.590
relay_a800 = 19.409
adaptive_a800 = 10.957

# ================= 画图设置 =================
FIG_W  = 3.3
ASPECT = 2.4                  # 框高比与 zero2 一致
FIG_H  = 1.47
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(FIG_W, FIG_H), 
                               gridspec_kw={'width_ratios': [3, 1]})
fig.subplots_adjust(left=0.12, right=0.95, bottom=0.27, top=0.85, wspace=0.15)

width = 0.25 # 柱宽

# ---------- 左子图：5090 (柱状图) ----------
x1 = np.arange(len(x_5090_labels))
b1 = ax1.bar(x1 - width, single_5090, width, label='Single path', color=colors[0], hatch=hatches[0], edgecolor='black', linewidth=0.2)
b2 = ax1.bar(x1, relay_5090, width, label='Path relay', color=colors[1], hatch=hatches[1], edgecolor='black', linewidth=0.2)
b3 = ax1.bar(x1 + width, adaptive_5090, width, label='Adaptive', color=colors[2], hatch=hatches[2], edgecolor='black', linewidth=0.2)

# ax1.set_title("RTX 5090", loc='center')
ax1.set_xticks(x1)
ax1.set_xticklabels(x_5090_labels)
ax1.set_ylabel("Persistence Time (s)")

for i, v in enumerate(adaptive_5090):
    ax1.text(x1[i] + width, v * 1.1, f"{v:.1f}", ha='center', va='bottom', fontsize=6.5, rotation=90, color='#4F81BD')

# ---------- 右子图：A800 (改为柱状图) ----------
x2 = np.array([0]) # 单点中心
# A800 只有一组数据，所以用 bar 画三根柱子
ax2.bar(x2 - width, single_a800, width, color=colors[0], hatch=hatches[0], edgecolor='black', linewidth=0.2)
ax2.bar(x2, relay_a800, width, color=colors[1], hatch=hatches[1], edgecolor='black', linewidth=0.2)
ax2.bar(x2 + width, adaptive_a800, width, color=colors[2], hatch=hatches[2], edgecolor='black', linewidth=0.2)

# ax2.set_title("A800", loc='center')


ax1.text(0.40, -0.30, "(a) E2", transform=ax1.transAxes,
          fontsize=8.5, va="top")
ax2.text(0.20, -0.30, "(b) E3", transform=ax2.transAxes,
          fontsize=8.5, va="top")




ax2.set_xticks(x2)
ax2.set_xticklabels(["24GB"])

# 标注数值 (注意这里 x2[0] 用来提取坐标数值)
ax2.text(x2[0] - width, single_a800 * 1.15, f"{single_a800:.1f}", ha='center', va='bottom', fontsize=6.5, rotation=90)
ax2.text(x2[0], relay_a800 * 1.15, f"{relay_a800:.1f}", ha='center', va='bottom', fontsize=6.5, rotation=90)
ax2.text(x2[0] + width, adaptive_a800 * 1.15, f"{adaptive_a800:.1f}", ha='center', va='bottom', fontsize=6.5, rotation=90, color='#4F81BD')

# ---------- 全局格式化 ----------
for ax in [ax1, ax2]:
    ax.set_yscale('log')
    ax.set_ylim(5, 300)
    ax.grid(axis='y', linestyle='--', alpha=0.6, color='#B8CCE4', zorder=0)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.tick_params(axis='y', which='both', length=2)
    
    if ax == ax2:
        ax.spines['left'].set_visible(False)
        ax.set_yticks([]) 
        ax.set_xticks([0])
        ax.set_xlim(-0.5, 0.5) # 稍微放宽一点 X 轴边界

ax1.set_yticks([10, 30, 100, 300])
ax1.get_yaxis().set_major_formatter(plt.ScalarFormatter())

# ---------- 顶部统一图例 ----------
handles = [b1, b2, b3]
labels = ['Single path', 'Path relay', 'Adaptive path relay']
fig.legend(handles, labels, loc='upper center', bbox_to_anchor=(0.5, 1.0), 
           ncol=3, frameon=False, handlelength=1.2, columnspacing=1.5, borderaxespad=0)

# 保存高分辨率图片 (不用 bbox_inches='tight', 页面尺寸严格等于 figsize, 框高比恒为 2.4)
plt.savefig("disk.pdf", dpi=300, format='pdf')
plt.show()