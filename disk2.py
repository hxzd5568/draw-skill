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

# ================= 颜色方案 =================
colors = [
    '#F4B183', # Single path (Orange)
    '#D9D9D9', # Path relay (Grey)
    '#DCE6F1', # Adaptive (Lightest Blue)
    '#B8CCE4',
    '#95B3D7',
    '#4F81BD',
    '#C6E0B4'
]

# 2. 定义条纹 (Matplotlib 的 hatch 参数)
hatches = [
    '',    # Single path
    '\\\\',# Path relay
    'xx',  # Adaptive
    '..',
    '---',
    '++',
    'oo'
]

# ================= 数据准备 (预测值) =================
# 5090 (E2): 4B / 7B / 14B
x_5090_labels = ['4B', '7B', '14B']
single_5090   = [317, 681, 1339]
relay_5090    = [127, 369, 517]
adaptive_5090 = [93, 138, 257]

# A800 (E3): 32B (单点)
single_a800   = 1969
relay_a800    = 346
adaptive_a800 = 195

# ================= 画图设置 =================
FIG_W  = 3.3
ASPECT = 2.4
FIG_H  = 1.47
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(FIG_W, FIG_H),
                               gridspec_kw={'width_ratios': [3, 1]})
fig.subplots_adjust(left=0.128, right=0.95, bottom=0.27, top=0.865, wspace=0.15)

width = 0.25 # 柱宽

# ---------- 左子图：5090 (柱状图) ----------
x1 = np.arange(len(x_5090_labels))
b1 = ax1.bar(x1 - width, single_5090, width, label='Single path', color=colors[0], hatch=hatches[0], edgecolor='black', linewidth=0.2)
b2 = ax1.bar(x1, relay_5090, width, label='Path relay', color=colors[1], hatch=hatches[1], edgecolor='black', linewidth=0.2)
b3 = ax1.bar(x1 + width, adaptive_5090, width, label='Adaptive', color=colors[2], hatch=hatches[2], edgecolor='black', linewidth=0.2)

ax1.set_xticks(x1)
ax1.set_xticklabels(x_5090_labels)
ax1.set_ylabel("Persistence Time (s)")

for i, v in enumerate(adaptive_5090):
    ax1.text(x1[i] + width, v * 1.1, f"{v:.0f}", ha='center', va='bottom', fontsize=6.5, rotation=90, color='#4F81BD')

# ---------- 右子图：A800 (柱状图) ----------
x2 = np.array([0])
ax2.bar(x2 - width, single_a800, width, color=colors[0], hatch=hatches[0], edgecolor='black', linewidth=0.2)
ax2.bar(x2, relay_a800, width, color=colors[1], hatch=hatches[1], edgecolor='black', linewidth=0.2)
ax2.bar(x2 + width, adaptive_a800, width, color=colors[2], hatch=hatches[2], edgecolor='black', linewidth=0.2)

ax1.text(0.40, -0.30, "(a) E2", transform=ax1.transAxes,
          fontsize=8.5, va="top")
ax2.text(0.20, -0.30, "(b) E3", transform=ax2.transAxes,
          fontsize=8.5, va="top")

ax2.set_xticks(x2)
ax2.set_xticklabels(["32B"])

# 标注数值
# ax2.text(x2[0] - width, single_a800 * 1.15, f"{single_a800:.0f}", ha='center', va='bottom', fontsize=6.5, rotation=90)
ax2.text(x2[0], relay_a800 * 1.15, f"{relay_a800:.0f}", ha='center', va='bottom', fontsize=6.5, rotation=90)
ax2.text(x2[0] + width, adaptive_a800 * 1.15, f"{adaptive_a800:.0f}", ha='center', va='bottom', fontsize=6.5, rotation=90, color='#4F81BD')

# ---------- 全局格式化 ----------
for ax in [ax1, ax2]:
    ax.set_yscale('log')
    ax.set_ylim(50, 3000)
    ax.grid(axis='y', linestyle='--', alpha=0.6, color='#B8CCE4', zorder=0)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.tick_params(axis='y', which='both', length=2)

    if ax == ax2:
        ax.spines['left'].set_visible(False)
        ax.set_yticks([])
        ax.set_xticks([0])
        ax.set_xlim(-0.5, 0.5)

ax1.set_yticks([50, 100, 300, 1000, 3000])
ax1.get_yaxis().set_major_formatter(plt.ScalarFormatter())

# ---------- 顶部统一图例 ----------
handles = [b1, b2, b3]
labels = ['Single path', 'Path relay', 'Adaptive path relay']
fig.legend(handles, labels, loc='upper center', bbox_to_anchor=(0.5, 1.0),
           ncol=3, frameon=False, handlelength=1.2, columnspacing=1.5, borderaxespad=0)

# 保存高分辨率图片
plt.savefig("disk2.pdf", dpi=300, format='pdf')
plt.savefig("disk2.png", dpi=300, format='png')
plt.show()
