import matplotlib.pyplot as plt
import numpy as np
import matplotlib as mpl

# ==========================================
# 1. 全局字体与样式设置 (Times 字体)
# ==========================================
mpl.rcParams['font.family'] = 'serif'
mpl.rcParams['font.serif'] = ['Times New Roman', 'Times', 'DejaVu Serif']
mpl.rcParams['mathtext.fontset'] = 'stix'
mpl.rcParams['axes.linewidth'] = 0.5
mpl.rcParams['pdf.fonttype'] = 42          # PDF 内嵌 TrueType，LaTeX 中可编辑

# ==========================================
# 2. 数据准备
# ==========================================
x_labels = ['1', '2', '3', '4', '5', '6']
x = np.arange(len(x_labels))

stage1  = np.array([1.531, 1.540, 1.537, 1.524, 1.529, 1.524])
stage2  = np.array([15.354, 10.472, 5.566, 1.73, 1.095, 1.043])
overlap = np.array([5.608, 10.713, 15.966, 21.230, 26.337, 31.513])

# ==========================================
# 3. 创建画布 (IEEE 单栏宽 3.5 英寸，宽高比 2.5:1)
# ==========================================
FIG_W = 3.3                 # 单栏宽度 (inch)，画幅略缩小
ASPECT = 2                # 宽高比
FIG_H = 1.39      # = 1.375
fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=300)

bar_width = 0.564 * 2 / 3   # 0.6 * 0.94, 柱宽减小 6%
edge_color = '#333333'
color_stage1 = '#C6E0B4'
color_stage2 = '#A4D08A'

# ==========================================
# 4. 绘制堆叠柱状图
# ==========================================
ax.bar(x, stage1, bar_width, color=color_stage1, edgecolor=edge_color,
       linewidth=0.5, label='Stage 1', zorder=2)
ax.bar(x, stage2, bar_width, bottom=stage1, color=color_stage2,
       edgecolor=edge_color, linewidth=0.5, hatch='..', label='Stage 2', zorder=2)
ax.bar(x, overlap, bar_width, bottom=stage1 + stage2, color='none',
       edgecolor='#BBBBBB', linewidth=0.5, label='Overlap', zorder=2)

# ==========================================
# 5. 坐标轴与细节
# ==========================================
Y_MIN = 1.0   # 对数轴下限，同时作为 Stage 1 的有效柱底
ax.set_xticks(x)
ax.set_xticklabels(x_labels, fontsize=7)
ax.set_xlabel('Gradient Accumulation Steps', fontsize=9)

ax.set_yscale('log')
ax.set_ylim(Y_MIN, 50)      # 下限贴到 1，柱底即基线；上限收紧让最高柱(~34)占满纵向

ax.set_ylabel('Load Latency (s)', fontsize=9)
ax.tick_params(axis='y', labelsize=7)
ax.tick_params(axis='x', length=3)
ax.set_yticks([1, 3, 10, 30])
ax.set_yticklabels(['1', '3', '10', '30'])

ax.spines['right'].set_visible(False)
ax.spines['top'].set_visible(False)
for spine in ax.spines.values():
    spine.set_linewidth(0.5)

ax.yaxis.grid(True, linestyle='--', linewidth=0.5, color='gray', alpha=0.5, zorder=1)

# ==========================================
# 7. 图例: 单行置于图上方 (色块 + 名称)
# ==========================================
ax.legend(loc='lower center', bbox_to_anchor=(0.5, 0.96), ncol=3, fontsize=7.6,
          frameon=False, handlelength=1.32, handleheight=0.96,
          columnspacing=1.08, borderpad=0.24)

# ==========================================
# 8. 手动锁定边距（关键：替代 tight_layout）
# ==========================================
fig.subplots_adjust(left=0.155, right=0.995, top=0.865, bottom=0.265)

# 不带 bbox_inches / pad_inches，页面尺寸严格等于 figsize -> 比例恒为 2.5:1
plt.savefig('latency_chart.pdf', format='pdf')
plt.savefig('latency_chart.png', format='png')
plt.show()