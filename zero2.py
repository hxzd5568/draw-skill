import matplotlib.pyplot as plt
import numpy as np
import matplotlib as mpl

# ==========================================
# 1. 全局字体与样式 (Times 衬线)
# ==========================================
mpl.rcParams['font.family'] = 'serif'
mpl.rcParams['font.serif'] = ['Times New Roman', 'Times', 'DejaVu Serif']
mpl.rcParams['mathtext.fontset'] = 'stix'
mpl.rcParams['axes.linewidth'] = 0.5
mpl.rcParams['hatch.linewidth'] = 0.4
mpl.rcParams['pdf.fonttype'] = 42          # PDF 内嵌 TrueType, LaTeX 中文字可编辑

# ==========================================
# 2. 数据: 4 个 ZeRO 设定 x 3 个方法
# ==========================================
groups = ['ZeRO-1', 'ZeRO-2', 'ZeRO-3', 'ZeRO-3 + Offload']

torch_v  = np.array([8.006, 8.100, 6.040, 7.534])    # baseline: torch
dstate_v = np.array([7.061, 7.212, 6.603, 6.438])    # baseline: datastates
stage1   = np.array([0.521, 0.524, 0.114, 0.675])    # ours: async load
stage2   = np.array([1.695, 0.513, 0.504, 0.303])    # ours: hot 预处理
overlap  = np.array([3.827, 15.065, 13.586, 15.672]) # ours: 与计算的 overlap

# ==========================================
# 3. 画布: IEEE 单栏宽 3.5 inch, 宽高比沿用 latency_chart (2.4)
# ==========================================
FIG_W  = 3.5
ASPECT = 2.4
FIG_H  = FIG_W / ASPECT
fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=300)

x     = np.arange(len(groups))
bar_w = 0.28          # 单根柱宽 (与 off 相等 -> 相邻柱边线贴合重叠)
off   = 0.28          # 组内三根柱的横向偏移 (torch | datastates | ours)

EC       = '#333333'
C_TORCH  = '#D4878F'  # baseline torch
C_DSTATE = '#E8C468'  # baseline datastates
C_S1     = '#A6B8C7'  # ours Stage 1
C_S2     = '#A4D08A'  # ours Stage 2

# ==========================================
# 4. 分组柱状图: 两组 baseline 实心色块 + ours 三段堆叠
# ==========================================
ax.bar(x - off, torch_v, bar_w, color=C_TORCH, edgecolor=EC, linewidth=0.5,
       label='Torch', zorder=2)
ax.bar(x, dstate_v, bar_w, color=C_DSTATE, edgecolor=EC, linewidth=0.5,
       label='Datastates', zorder=2)
ax.bar(x + off, stage1, bar_w, color=C_S1, edgecolor=EC, linewidth=0.5,
       label='Stage 1', zorder=2)
ax.bar(x + off, stage2, bar_w, bottom=stage1, color=C_S2, edgecolor=EC,
       linewidth=0.5, hatch='..', label='Stage 2', zorder=2)
ax.bar(x + off, overlap, bar_w, bottom=stage1 + stage2, color='none',
       edgecolor='#BBBBBB', linewidth=0.5, label='Overlap', zorder=2)

# ==========================================
# 5. 坐标轴 (先定限, 后续标签要用 log 定位)
# ==========================================
Y_MIN, Y_MAX = 0.05, 30.0

ax.set_xticks(x)
ax.set_xticklabels(groups, fontsize=5.5, fontweight='bold')
ax.set_xlabel('ZeRO Configuration', fontsize=8, fontweight='bold')
ax.set_xlim(-0.55, len(groups) - 0.38)     # 右侧留一点白, 给窄色块的外置标签

ax.set_yscale('log')
ax.set_ylim(Y_MIN, Y_MAX)
ax.set_ylabel('Load Latency (s)', fontsize=8, fontweight='bold')
ax.set_yticks([0.1, 1, 10])
ax.set_yticklabels(['0.1', '1', '10'])
ax.tick_params(axis='y', labelsize=7)
ax.tick_params(axis='x', length=3)

ax.spines['right'].set_visible(False)
ax.spines['top'].set_visible(False)
for spine in ax.spines.values():
    spine.set_linewidth(0.5)
ax.yaxis.grid(True, linestyle='--', linewidth=0.5, color='gray', alpha=0.5, zorder=1)

# ==========================================
# 6. 数值标签
#    - Log 坐标下用几何平均求色块视觉中心
#    - 色块太窄(放不下文字)时, 标签自动移到该柱右侧, 避免压线
# ==========================================
BOX = dict(facecolor='white', edgecolor='none', alpha=0.80, pad=0.15)

def log_center(bottom, top):
    return np.sqrt(bottom * top)

def seg_pt(bottom, top):
    """该色块在当前画布上的像素高度(pt), 对数坐标下解析计算"""
    axes_h_pt = ax.get_position().height * fig.get_figheight() * 72.0
    span = np.log10(Y_MAX) - np.log10(Y_MIN)
    return axes_h_pt * (np.log10(top) - np.log10(bottom)) / span

FS_SEG, FS_BASE = 4.5, 5.0
NEED_PT = 6.2          # 4.5pt 字 + 白色底衬的实际占高

for i in range(len(x)):
    # 两条 baseline: 竖排写在柱内
    ax.text(x[i] - off, log_center(Y_MIN, torch_v[i]), f'{torch_v[i]:.2f}',
            ha='center', va='center', rotation=90, color='black', fontsize=FS_BASE)
    ax.text(x[i], log_center(Y_MIN, dstate_v[i]), f'{dstate_v[i]:.2f}',
            ha='center', va='center', rotation=90, color='black', fontsize=FS_BASE)

    # ours 三段: Stage 1 (红) / Stage 2 (黑) / Overlap (黑)
    segs = [(Y_MIN, stage1[i], f'{stage1[i]:.2f}', '#B71C1C', 'bold'),
            (stage1[i], stage1[i] + stage2[i], f'{stage2[i]:.2f}', 'black', 'normal'),
            (stage1[i] + stage2[i], stage1[i] + stage2[i] + overlap[i],
             f'{overlap[i]:.2f}', 'black', 'normal')]
    for bottom, top, txt, color, weight in segs:
        yc = log_center(bottom, top)
        if seg_pt(bottom, top) >= NEED_PT:
            ax.text(x[i] + off, yc, txt, ha='center', va='center', color=color,
                    fontsize=FS_SEG, fontweight=weight, bbox=BOX, zorder=4)
        else:   # 色块过窄: 标注外移到柱子右侧
            ax.text(x[i] + off + bar_w / 2 + 0.025, yc, txt, ha='left', va='center',
                    color=color, fontsize=FS_SEG, fontweight=weight,
                    bbox=BOX, zorder=4)

# ==========================================
# 7. 图例: 单行置于图上方 (色块 + 名称)
# ==========================================
handles, labels = ax.get_legend_handles_labels()
hl = dict(zip(labels, handles))
order = ['Torch', 'Datastates', 'Stage 1', 'Stage 2', 'Overlap']
ax.legend([hl[k] for k in order], order, loc='lower center',
          bbox_to_anchor=(0.5, 1.005), ncol=5, fontsize=6, frameon=False,
          handlelength=1.32, handleheight=0.96, columnspacing=1.08, borderpad=0.24)

# ==========================================
# 8. 手动锁定边距 (不用 tight_layout / bbox_inches='tight',
#    否则 PDF 页面尺寸会与 figsize 脱钩、比例失控)
# ==========================================
fig.subplots_adjust(left=0.155, right=0.995, top=0.855, bottom=0.30)

import sys
out = sys.argv[1] if len(sys.argv) > 1 else 'zero2.pdf'
plt.savefig(out, format='pdf')
print('saved:', out)