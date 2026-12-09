import matplotlib.pyplot as plt
import numpy as np

# 1. 字体与基础设置
plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman"],
    "font.size": 10,
    "axes.labelsize": 12,
    "axes.titlesize": 12,
    "axes.titleweight": "bold", # 子图标题加粗
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 10,
    "axes.linewidth": 0.8,
    "hatch.linewidth": 0.5, # 细纹理
    "pdf.fonttype": 42,
})

# 2. 配色与纹理规范
# (颜色, 纹理)
styles = [
    ('#A9D18E', '\\\\'), # 浅绿 反斜线
    ('#FFD966', '//'),   # 浅黄 正斜线
    ('#8EAADB', '--'),   # 浅蓝 横线
    ('#F4B6C2', 'xx'),   # 浅粉 交叉
    ('#B4A7D6', '..')    # 浅紫 点
]

# 3. 绘图核心逻辑 (伪代码)
fig, axes = plt.subplots(1, 4, figsize=(14, 3), sharey=True)
x = np.arange(4) # 假设X轴有4个刻度 (1, 2, 4, 8)
width = 0.15     # 柱子宽度，要细
num_bars = len(styles)

for i, ax in enumerate(axes):
    for j, (color, hatch) in enumerate(styles):
        # 计算偏移量，让柱子居中
        offset = (j - num_bars/2 + 0.5) * width
        # 画柱子
        bars = ax.bar(x + offset, data[j], width, 
                      color=color, hatch=hatch, 
                      edgecolor='black', linewidth=0.5)
        
        # 4. 核心：柱内文字标注
        for bar, text in zip(bars, speedup_text[j]):
            ax.text(
                bar.get_x() + bar.get_width() / 2.0, 
                bar.get_height() - 2, # 放在柱顶稍下
                text, 
                ha='center', va='top', 
                rotation=90, 
                fontsize=9,
                bbox=dict(facecolor='white', alpha=0.8, edgecolor='none', pad=0.2)
            )

    # 5. 坐标轴与网格
    ax.set_title(titles[i])
    ax.set_xticks(x)
    ax.set_xticklabels(['1', '2', '4', '8'])
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    # 图2如果有水平虚线参考线，可以加：
    # ax.axhline(y=threshold, color='black', linestyle='--', linewidth=1, zorder=0)

# 6. 全局图例
handles = [plt.Rectangle((0,0),1,1, facecolor=c, hatch=h, edgecolor='black', linewidth=0.5) for c, h in styles]
fig.legend(handles, labels, loc='upper center', bbox_to_anchor=(0.5, 1.1), 
           ncol=len(styles), frameon=False)

plt.tight_layout()
plt.show()