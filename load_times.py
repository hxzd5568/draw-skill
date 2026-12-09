import matplotlib.pyplot as plt
import numpy as np
from collections import OrderedDict
from matplotlib.patches import Patch
import matplotlib.colors as mcolors

# ================= 字体与排版设置 (适配 IEEE 双栏宽度) =================
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman', 'Times', 'Liberation Serif', 'DejaVu Serif']
plt.rcParams['font.size'] = 8
plt.rcParams['axes.titlesize'] = 8
plt.rcParams['axes.labelsize'] = 8
plt.rcParams['xtick.labelsize'] = 6.5
plt.rcParams['ytick.labelsize'] = 6.5
plt.rcParams['legend.fontsize'] = 6.5
plt.rcParams['hatch.linewidth'] = 0.4
plt.rcParams['pdf.fonttype'] = 42   # 嵌入 TrueType，LaTeX 中文字可编辑

# ================= 画布尺寸：ACM 双栏全宽 =================
N_COLS = 6                 # 0.5B / 1.8B / 4B / 7B / 14B / 32B
FIG_W = 7.0                # ACM(acmart sigconf)双栏全宽: 8.5in - 2×54pt = 7.0in, 单栏 3.33in
FIG_H = 1.10                # 原脚本高度，宽高比 = 4.67

# ---------- 加速比箭头样式 ----------
ARROW_COLOR = '#D32F2F'     # 顶部横线 + 竖直箭头 + 文字颜色
ARROW_LW = 0.6              # 线宽
SPD_FONTSIZE = 6.5          # 加速比字号
# 加速比文字与箭头的水平错开量（单位 = ours 柱宽 bar_w 的倍数）
#   箭头保持完整一条不被切断，文字整体右移，与箭头、ours 数值标签互不重叠
#   0.00 = 压在箭头上（会重叠）；1.45 = 默认；想更靠右就调大，如 1.8 / 2.2
SPD_DX = 1.45

# ---------- 读取 tsv ----------
rows = []
try:
    with open('load_time_data.tsv', encoding='utf-8') as f:
        f.readline()  # header
        for line in f:
            line = line.rstrip('\n')
            if not line.strip():
                continue
            model, zero, config, s0, s1, total = line.split('\t')
            rows.append((model.strip(), zero.strip(), config.strip(),
                         float(s0), float(s1), float(total)))
except FileNotFoundError:
    print('未找到 load_time_data.tsv 文件，请确保该文件在当前目录下。')

# ---------- 只保留 zero 字段含 z3 的行(含 z3+offload)，按 model 出现顺序组织 ----------
groups = OrderedDict()
for model, zero, config, s0, s1, total in rows:
    if 'z3' not in zero.lower():
        continue
    groups.setdefault((model, zero), []).append((config, s0, s1, total))

# 若数据组超过 N_COLS，截断；不足则补空组占位
group_keys = list(groups.keys())[:N_COLS]
while len(group_keys) < N_COLS:
    group_keys.append(None)   # None 表示空占位

# ================= 配置项精简 =================
config_order = [
    'async_load (torch) == 0',
    'async_load (datastates) == 0',
    'async_load (datastates) == 1',
    'async_load + hot == 1',
]
legend_labels = ['Torch', 'DataStates', 'CxlCheck', 'CxlCheck\n+ Hot']

# ---------- 配色方案 ----------
SCHEME = 2   # 1: 蓝粉方案; 2: 浅色方案(黑框、无条纹)

def _dark(c, f=0.8):
    rgb = mcolors.hex2color(c)
    return tuple([max(0, v * f) for v in rgb])

# bar_spec[i] = (底色, 顶色('dark' = 加深底色), 底边框, 顶边框, 底纹, 顶纹)
if SCHEME == 1:
    # 方案 1: 浅蓝 / 中蓝 / 浅粉 / 珊瑚粉; ds async 与 hot 上下同色、条纹不同
    bar_spec = [
        ('#AFC7E8', 'dark', 'dark', 'white', None, None),      # torch
        ('#70A5D9', 'dark', 'dark', 'white', None, None),      # ds sync
        ('#F9BEB9', '#F9BEB9', 'dark', 'white', '||', '++'),   # ds async
        ('#F0868C', '#F0868C', 'dark', 'white', '////', '\\\\'), # hot + async
    ]
else:
    # 方案 2: 极浅蓝 / 灰绿 / 浅灰紫 / 长春花蓝 / 薄荷绿 / 草绿, 全黑框、无条纹
    bar_spec = [
        ('#DCEEFC', 'dark', 'black', 'black', None, None),      # torch
        ('#B7CEE4', 'dark', 'black', 'black','..', '..',),      # ds sync
        ('#BEC0DA', '#8E94D7', 'black', 'black', '////', '////'),   # ds async: 相近两色
        ('#DDEFD4', '#ADDC8B', 'black', 'black',  None, None),   # hot + async: 相近两色
    ]

bar_styles = []
for cb, ct, eb, et, hb, ht in bar_spec:
    c_top = _dark(cb) if ct == 'dark' else ct
    c_edge_b = _dark(cb) if eb == 'dark' else eb
    bar_styles.append((cb, c_top, c_edge_b, et, hb, ht))

# ================= 画图：1 行 N_COLS 列 =================
fig, axes = plt.subplots(1, N_COLS, figsize=(FIG_W, FIG_H),
                         constrained_layout=False)
if N_COLS == 1:
    axes = [axes]

fig.subplots_adjust(left=0.042, right=0.91, bottom=0.22, top=0.97, wspace=0.35)

n_cfg = len(config_order)
bar_w = 0.8 / n_cfg
X_LIM = (-0.52, 0.80)                 # 统一横轴范围：右侧给 ours 数值标签 + 加速比留位

for idx, ax in enumerate(axes):
    gkey = group_keys[idx]

    # ---------- 空占位组：只保留坐标轴框架 ----------
    if gkey is None:
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_ylim(0, 1)
        ax.set_xlim(*X_LIM)
        ax.grid(axis='y', linestyle='--', alpha=0.35)
        ax.spines['top'].set_color('gray')
        ax.spines['right'].set_color('gray')
        if idx == 0:
            ax.set_ylabel('Time (s)', fontsize=6.5)
        continue

    # ---------- 正常数据组 ----------
    items = groups[gkey]
    d = {c: (s0, s1, t) for c, s0, s1, t in items}

    # 先算本组最大 total，保证各柱标签高度基准一致
    max_total = max((d[c][2] for c in config_order if c in d), default=0.0)

    xs = {}
    cfg_ours = config_order[3]
    for ci, cfg in enumerate(config_order):
        if cfg not in d:
            continue
        s0, s1, t = d[cfg]
        x = -0.4 + bar_w * (ci + 0.5)
        xs[cfg] = (x, t)

        c_base, c_top, c_edge_b, c_edge_t, hb, ht = bar_styles[ci]

        ax.bar(x, s0, bar_w, color=c_base, edgecolor=c_edge_b,
               linewidth=0.3, hatch=hb)
        ax.bar(x, s1, bar_w, bottom=s0, color=c_top,
               edgecolor=c_edge_t, linewidth=0.3, hatch=ht)

        if t > 0:
            lx = x + bar_w * 0.62 if cfg == cfg_ours else x
            ax.text(lx, t + max_total * 0.02, f'{t:.1f}', ha='center',
                    va='bottom', fontsize=6.5, rotation=90)

    # ---------- 加速比标注 ----------
    # 顶部 "T" 字头横线：高度 = torch / datastates 中较低那根柱的柱顶，
    #                    横向只占 ours 柱的宽度（与 ours 色块等长、居中）
    # 竖直箭头：从横线中点（ours 柱心）一条完整线向下，指到 ours 柱顶中心
    # 加速比文字：与箭头同高的中点位置，整体右移错开，竖排 90 度、无背景无边框
    if cfg_ours in xs:
        cand = [(xs[c][1], xs[c][0]) for c in (config_order[0], config_order[1])
                if c in xs]
        if cand:
            base_t, base_x = min(cand, key=lambda v: v[0])   # 较低者的高度
            ours_x, ours_t = xs[cfg_ours]
            if base_t > 0 and ours_t > 0 and base_t > ours_t:
                speedup = base_t / ours_t
                mid_y = (base_t + ours_t) / 2.0

                # 1) 顶部 "T" 字头横线：宽度 = ours 色块宽度 bar_w，以 ours 柱心居中
                ax.plot([ours_x - bar_w / 2.0, ours_x + bar_w / 2.0],
                        [base_t, base_t],
                        color=ARROW_COLOR, lw=ARROW_LW,
                        solid_capstyle='butt', zorder=6)

                # 2) 完整的一条竖直箭头（中间不断开）：横线中点 -> ours 柱顶
                ax.annotate(
                    '', xy=(ours_x, ours_t), xycoords='data',
                    xytext=(ours_x, base_t), textcoords='data',
                    arrowprops=dict(arrowstyle='-|>', color=ARROW_COLOR,
                                    lw=ARROW_LW, shrinkA=0.0, shrinkB=1.0,
                                    mutation_scale=8),
                    zorder=6)

                # 3) 加速比文字：高度仍是箭头中点，水平右移与箭头错开
                ax.text(ours_x + bar_w * SPD_DX, mid_y, f'{speedup:.1f}x',
                        ha='center', va='center',
                        fontsize=SPD_FONTSIZE, rotation=90,
                        fontweight='normal', color=ARROW_COLOR, zorder=7)

    model_name, zero_name = gkey
    short_model = model_name.split('(')[0]      # 去掉 (2*4090) 之类后缀
    card = ''
    if '(' in model_name:
        card =  model_name.split('(')[1].strip(')')  # tsv 括号内的卡, 如 (2*4090)
    zlabel = 'ZeRO-3' + ('+offload' if 'offload' in zero_name.lower() else '')
    ax.set_xticks([0])
    ax.set_xticklabels([f'{short_model} {zlabel}\n{card}'], fontsize=6.5)
    ax.tick_params(axis='x', length=0, pad=4.33)
    # 最后一组留白更大，柱子相对框更矮；其余保持 1.3{{}}
    headroom = 1.40 if idx == N_COLS - 1 else 1.3
    ax.set_ylim(0, max_total * headroom if max_total > 0 else 1)
    ax.set_xlim(*X_LIM)

    if idx == 0:
        ax.set_ylabel('Time (s)', fontsize=6.5)
    ax.grid(axis='y', linestyle='--', alpha=0.35)
    ax.spines['top'].set_color('gray')
    ax.spines['right'].set_color('gray')
    ax.tick_params(axis='y', length=1, pad=1.5)

# ================= 统一图例:竖排,置于最后一个子图右侧 =================
legend_elems = []
for i, lab in enumerate(legend_labels):
    c_base, c_top, c_edge_b, c_edge_t, hb, ht = bar_styles[i]
    legend_elems.append(Patch(facecolor=c_base, edgecolor=c_edge_b,
                              linewidth=0.4, hatch=hb,
                              label=lab))

axes[-1].legend(handles=legend_elems, loc='center left',
                bbox_to_anchor=(1, 0.5), ncol=1, fontsize=6.5,
                frameon=False, handlelength=1.2, labelspacing=0.6,
                columnspacing=1.0, borderaxespad=0)

plt.savefig('load_times.pdf', dpi=300)   # 不加 bbox_inches，锁死页面尺寸
plt.savefig('load_times.png', dpi=600)
plt.show()
