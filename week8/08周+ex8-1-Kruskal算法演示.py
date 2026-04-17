# -*- coding: utf-8 -*-
"""
Kruskal算法 - 10行核心代码实现最小生成树
应用场景：5G基站最优连接布局
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyArrowPatch
import numpy as np

# 配置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'STHeiti']
plt.rcParams['axes.unicode_minus'] = False


# ========== 核心：10行Kruskal算法 ==========
def kruskal_10_lines(edges, n):
    """
    Kruskal最小生成树 - 极简10行核心
    edges: [(u, v, weight), ...] 边集数组
    n: 顶点数
    返回: (最小生成树边列表, 总成本)
    """
    parent = list(range(n))  # 1. 并查集初始化
    
    def find(x):  # 2. 查找根节点（路径压缩）
        if parent[x] != x:
            parent[x] = find(parent[x])
        return parent[x]
    
    edges.sort(key=lambda e: e[2])  # 3. 按权重排序（贪心核心）
    mst, cost = [], 0  # 4. 初始化结果
    
    for u, v, w in edges:  # 5. 遍历排序后的边
        if find(u) != find(v):  # 6. 判断是否成环
            parent[find(u)] = find(v)  # 7. 合并集合
            mst.append((u, v, w))  # 8. 加入MST
            cost += w  # 9. 累加成本
    
    return mst, cost  # 10. 返回结果
# =========================================


# ========== 5G基站布局场景 ==========
# 定义6个5G基站位置（模拟城市区域）
stations = {
    0: (1, 5, '中心站'),   # 市中心
    1: (4, 6, '北区站'),   # 北部
    2: (7, 5, '东区站'),   # 东部
    3: (6, 2, '南区站'),   # 南部
    4: (3, 2, '西区站'),   # 西部
    5: (4, 4, '副中心站')  # 副中心
}

# 所有可能的连接方案（边集数组）
# (起点, 终点, 成本) - 成本单位：百万元
all_connections = [
    (0, 1, 5),   # 中心-北区: 500万
    (0, 4, 3),   # 中心-西区: 300万
    (0, 5, 2),   # 中心-副中心: 200万
    (1, 2, 4),   # 北区-东区: 400万
    (1, 5, 3),   # 北区-副中心: 300万
    (2, 3, 3),   # 东区-南区: 300万
    (2, 5, 4),   # 东区-副中心: 400万
    (3, 4, 2),   # 南区-西区: 200万
    (3, 5, 5),   # 南区-副中心: 500万
    (4, 5, 4)    # 西区-副中心: 400万
]

print("=" * 60)
print("🏗️  5G基站网络建设 - Kruskal最小生成树优化")
print("=" * 60)

print("\n【场景说明】")
print("城市有6个5G基站，需要光纤连接形成通信网络")
print("目标：用最少成本连通所有基站\n")

print("【所有可能连接方案】（边集数组）")
print("起点 -> 终点    成本(百万元)")
print("-" * 30)
for u, v, w in all_connections:
    print(f"{stations[u][2]} -> {stations[v][2]}    {w}00万")

# 运行Kruskal算法
mst, total_cost = kruskal_10_lines(all_connections, 6)

print("\n" + "=" * 60)
print("【Kruskal算法结果】最小生成树")
print("=" * 60)
print("选中的连接方案：")
for u, v, w in mst:
    print(f"✓ {stations[u][2]} - {stations[v][2]}  成本: {w}00万")

print(f"\n💰 最小总成本: {total_cost}00万 = {total_cost * 100}万元")
print(f"📊 节省成本: {sum(e[2] for e in all_connections) - total_cost}00万元")
print(f"🎯 成本优化率: {(1 - total_cost/sum(e[2] for e in all_connections)) * 100:.1f}%")


# ========== 可视化：绘制5G基站布局 ==========
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))

# 左图：所有可能连接（灰色，表示备选方案）
ax1.set_xlim(0, 8)
ax1.set_ylim(0, 7)
ax1.set_title('方案A：所有可能连接（未优化）', fontsize=16, fontweight='bold', pad=15)
ax1.set_xlabel('东西方向 (km)', fontsize=12)
ax1.set_ylabel('南北方向 (km)', fontsize=12)
ax1.grid(True, alpha=0.3, linestyle='--')

# 画所有可能的边（灰色虚线）
for u, v, w in all_connections:
    x1, y1 = stations[u][:2]
    x2, y2 = stations[v][:2]
    ax1.plot([x1, x2], [y1, y2], 'gray', linewidth=1.5, 
             linestyle='--', alpha=0.4, zorder=1)
    # 标注成本
    mid_x, mid_y = (x1+x2)/2, (y1+y2)/2
    ax1.text(mid_x, mid_y, f'{w}00万', fontsize=8, 
            ha='center', bbox=dict(boxstyle='round,pad=0.3', 
            facecolor='white', alpha=0.7, edgecolor='gray'))

# 画基站（灰色圆圈）
for idx, (x, y, name) in stations.items():
    circle = plt.Circle((x, y), 0.3, color='lightgray', 
                        ec='black', linewidth=2, zorder=10)
    ax1.add_patch(circle)
    ax1.text(x, y-0.6, name, ha='center', fontsize=10, 
            fontweight='bold', color='gray')

# 总成本标注
total_all = sum(e[2] for e in all_connections)
ax1.text(4, 6.5, f'总成本: {total_all}00万元', fontsize=14, 
        ha='center', bbox=dict(boxstyle='round,pad=0.5', 
        facecolor='red', alpha=0.2, edgecolor='red', linewidth=2))


# 右图：最小生成树（绿色，优化方案）
ax2.set_xlim(0, 8)
ax2.set_ylim(0, 7)
ax2.set_title('方案B：Kruskal最小生成树（优化后）', fontsize=16, fontweight='bold', pad=15)
ax2.set_xlabel('东西方向 (km)', fontsize=12)
ax2.set_ylabel('南北方向 (km)', fontsize=12)
ax2.grid(True, alpha=0.3, linestyle='--')

# 画最小生成树的边（绿色粗线）
for u, v, w in mst:
    x1, y1 = stations[u][:2]
    x2, y2 = stations[v][:2]
    ax2.plot([x1, x2], [y1, y2], 'green', linewidth=3, 
             alpha=0.8, zorder=2)
    # 标注成本（绿色）
    mid_x, mid_y = (x1+x2)/2, (y1+y2)/2
    ax2.text(mid_x, mid_y, f'{w}00万', fontsize=9, 
            ha='center', fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.3', 
            facecolor='lightgreen', alpha=0.9, 
            edgecolor='green', linewidth=1.5))

# 画基站（彩色圆圈，表示激活）
colors = ['red', 'blue', 'orange', 'purple', 'brown', 'pink']
for idx, (x, y, name) in stations.items():
    circle = plt.Circle((x, y), 0.3, color=colors[idx], 
                        ec='black', linewidth=2, zorder=10)
    ax2.add_patch(circle)
    ax2.text(x, y-0.6, name, ha='center', fontsize=10, 
            fontweight='bold', color='darkgreen')
    # 画基站图标（小三角天线）
    triangle = patches.FancyBboxPatch((x-0.1, y), 0.2, 0.3,
                                     boxstyle="round,pad=0.01",
                                     facecolor='gold', 
                                     edgecolor='black', linewidth=1,
                                     zorder=11)
    ax2.add_patch(triangle)

# 优化结果标注
ax2.text(4, 6.5, f'最小成本: {total_cost}00万元\n节省: {total_all-total_cost}00万 ({(1-total_cost/total_all)*100:.1f}%)', 
        fontsize=14, ha='center', fontweight='bold',
        bbox=dict(boxstyle='round,pad=0.5', 
        facecolor='lightgreen', alpha=0.3, 
        edgecolor='green', linewidth=2))

plt.tight_layout()
plt.savefig('5G_kruskal_optimization.png', dpi=150, bbox_inches='tight')
print("\n✅ 可视化图表已保存: 5G_kruskal_optimization.png")
plt.show()

print("\n" + "=" * 60)
print("🎓 算法要点")
print("=" * 60)
print("1. Kruskal核心思想：贪心 + 并查集防环")
print("2. 边集数组存储：简单列表，适合边操作")
print("3. 时间复杂度：O(E log E)，主要是排序")
print("4. 实际应用：通信网络、电网、交通规划")
print("5. 代码简洁：10行核心逻辑，易实现")
print("=" * 60)
