import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
import matplotlib.ticker as ticker

# ================= 字体与排版设置 =================
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman']
plt.rcParams['font.size'] = 8
plt.rcParams['axes.titlesize'] = 8
plt.rcParams['axes.labelsize'] = 8
plt.rcParams['xtick.labelsize'] = 7
plt.rcParams['ytick.labelsize'] = 7

# ================= 颜色提取 =================
colors_9 = [
    "#3182BD", "#D95F02", "#984EA3", "#4DAFAF",
    "#8DC63F", "#FEE066", "#E84A48", "#9C9EDE", "#CCCCCC"
]

# ================= 数据准备 =================

# --- 子图 1 数据：连续写速率 ---
gb_ranges = np.arange(0, 80)
avg_mibs = np.array([
    1964.7, 6483.8, 7420.9, 5061.9, 3502.9, 3504.3, 3484.5, 3107.5, 3516.5, 3492.9,
    3507.4, 3495.8, 3472.1, 3463.1, 3486.5, 3489.5, 3507.6, 3406.7, 3454.0, 3504.2,
    3491.7, 3520.9, 3499.4, 3502.3, 3500.2, 3509.9, 3515.9, 3510.5, 3489.8, 3491.7,
    3504.7, 3442.7, 3485.9, 3514.9, 3509.9, 3502.8, 3466.4, 3500.2, 3494.0, 3208.3,
    3488.5, 3520.0, 3474.8, 3491.7, 3486.5, 3480.9, 3491.5, 3501.2, 3456.2, 3489.2,
    3517.6, 3508.9, 3493.2, 3511.3, 3511.5, 3501.6, 3510.3, 3510.1, 3515.0, 3500.3,
    3328.6, 3505.0, 3500.4, 3499.8, 3510.7, 3499.9, 3507.0, 3518.1, 3505.9, 3509.9,
    3494.0, 3467.9, 3522.9, 3489.0, 3503.1, 3512.9, 3487.5, 3505.6, 3496.9, 3508.9
])
avg_gbs = avg_mibs / 1024.0

# --- 子图 2 数据：并发数变化 ---
numjobs_all = [1, 2, 4, 8, 16, 32, 64]
total_bw_gbs_all = [10.2, 13.2, 13.9, 13.9, 13.9, 13.9, 13.9]
clat_avg_ms_all = [6.1, 9.5, 18.0, 35.3, 70.6, 141, 281]

# 只保留 Number of Jobs <= 16
numjobs = [1, 2, 4, 8, 16]
total_bw_gbs = total_bw_gbs_all[:5]
clat_avg_ms = clat_avg_ms_all[:5]

# ================= 画图设置 =================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(3.5, 1.08), constrained_layout=False)
fig.subplots_adjust(
    left=0.16, right=0.95, bottom=0.20, top=0.92,
    wspace=0.45
)

# ---------- 子图 1：连续写速率折线图 ----------
ax1.plot(gb_ranges, avg_gbs, color=colors_9[0], linewidth=1.0, alpha=0.9)
ax1.fill_between(gb_ranges, avg_gbs, color=colors_9[0], alpha=0.15)

ax1.set_xlabel("Data Volume Range (GB)")
ax1.set_ylabel("Write Speed (GB/s)", color=colors_9[0])

ax1.set_xlim(0, 40)
ax1.set_ylim(0, 8)
ax1.xaxis.set_major_locator(ticker.MultipleLocator(10))
ax1.grid(axis='both', linestyle='--', alpha=0.3, color=colors_9[8], zorder=1)
ax1.spines['top'].set_visible(False)
ax1.spines['right'].set_visible(False)

ax1.annotate('Cache Buffering', xy=(2, 7.25), xytext=(12, 6.5),
             arrowprops=dict(facecolor='black', arrowstyle='->', lw=0.6),
             fontsize=7, color='black', alpha=0.8)

# ---------- 子图 2：并发数影响带宽/延迟双轴图 ----------
bars = ax2.bar(numjobs, total_bw_gbs, color=colors_9[3], width=0.5,
               edgecolor='black', linewidth=0.4, alpha=0.85, label='Total Bandwidth')
ax2.set_xlabel("Number of Jobs (Concurrency)")
ax2.set_ylabel("BandW (GiB/s)", color=colors_9[3])
ax2.tick_params(axis='y', colors=colors_9[3])
ax2.set_ylim(0, 22)
ax2.set_xscale('log', base=2)
ax2.set_xticks(numjobs)
ax2.set_xticklabels(numjobs)
ax2.grid(axis='y', linestyle='--', alpha=0.3, color=colors_9[8], zorder=1)
ax2.spines['top'].set_visible(False)
ax2.spines['right'].set_visible(False)

ax2_twin = ax2.twinx()
line = ax2_twin.plot(numjobs, clat_avg_ms, color=colors_9[6], marker='s',
                     markersize=3.5, linewidth=1.0, label='Avg Completion Latency')

ax2_twin.set_ylabel("Latency (ms)", color=colors_9[6])
ax2_twin.tick_params(axis='y', colors=colors_9[6])
ax2_twin.set_ylim(0, 350)
ax2_twin.spines['top'].set_visible(False)
ax2_twin.spines['left'].set_visible(False)
ax2_twin.spines['right'].set_linewidth(0.8)
ax2_twin.spines['right'].set_color(colors_9[6])

legend_elements_2 = [
    Patch(facecolor=colors_9[3], edgecolor='black', label='Bandwidth'),
    Line2D([0], [0], color=colors_9[6], marker='s', markersize=3.5, label='Latency')
]
ax2.legend(handles=legend_elements_2, loc='upper left', fontsize=7,
           frameon=False, handlelength=1.2)

plt.savefig("io_benchmark_subplots.pdf", dpi=300, bbox_inches='tight')
plt.show()