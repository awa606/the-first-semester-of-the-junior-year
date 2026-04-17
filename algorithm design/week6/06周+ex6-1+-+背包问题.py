# -*- coding: utf-8 -*-
"""
Created on Sun Oct 26 18:07:05 2025

@author: Administrator
"""


import numpy as np
import matplotlib.pyplot as plt

# 0/1背包问题的输入数据
w = [1, 3, 4]  # 物品重量列表 (kg): 物品1=1kg, 物品2=3kg, 物品3=4kg
v = [1, 4, 5]  # 物品价值列表 ($): 物品1=1元, 物品2=4元, 物品3=5元
W = 7           # 背包最大容量 (kg)
n_items = len(v)  # 物品数量 (本例中为3)

# 用零初始化DP表格
# dp_knap[i][j] 表示使用前i个物品、容量j的最大价值
# 行: 0 到 n_items (0表示无物品); 列: 0 到 W (0表示无容量)
dp_knap = np.zeros((n_items + 1, W + 1), dtype=int)

# 使用自底向上动态规划填充 DP表格
for i in range(1, n_items + 1):  # 遍历物品 (1 到 n_items)
    for j in range(1, W + 1):    # 遍历容量 (1 到 W)
        # 检查当前物品 (i-1) 是否能放入容量j
        if w[i-1] <= j:
            # 选择最大值:
            # 1. 包含物品 i-1: value[i-1] + 剩余容量的价值
            # 2. 排除物品 i-1: 来自上一行 (相同容量) 的价值
            dp_knap[i][j] = max(v[i-1] + dp_knap[i-1][j - w[i-1]], dp_knap[i-1][j])
        else:
            # 如果物品 i-1 太重，排除它 (复制上一行的值)
            dp_knap[i][j] = dp_knap[i-1][j]

# 打印使用所有物品和满容量可实现的最大价值
print(f"背包最大价值: {dp_knap[n_items][W]}")  # 最终答案在 dp_knap[3][7]

# 打印DP表格以供检查
print("DP表格:")  # 显示每个子问题 (i 个物品, j 容量) 的最大价值
for row in dp_knap:
    print(row)

# 将DP表格可视化为热图
# 颜色表示值: 越深表示越高价值
plt.imshow(dp_knap, cmap='viridis')  # 使用viridis颜色映射以获得渐变效果
plt.title('Knapsack DP Heatmap')     # 图表标题
plt.xlabel('Capacity')               # X轴: 背包容量 (0 到 7)
plt.ylabel('Items')                  # Y轴: 考虑的物品数量 (0 到 3)
plt.colorbar()                      # 添加颜色栏以显示值尺度
plt.show()                          # 显示热图






