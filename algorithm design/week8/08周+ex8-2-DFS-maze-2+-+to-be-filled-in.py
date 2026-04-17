# -*- coding: utf-8 -*-
"""
Created on Sat Aug 15 12:26:41 2025

@author: Administrator
"""

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import numpy as np

# 定义迷宫数据：0表示可走路径，1表示墙壁
maze = np.array([
    [1, 1, 1, 1, 1, 1, 1],
    [1, 0, 0, 0, 1, 0, 1],
    [1, 0, 1, 0, 1, 0, 1],
    [1, 0, 1, 0, 0, 0, 1],
    [1, 0, 1, 1, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 1],
    [1, 1, 1, 1, 1, 1, 1]
])

start = (1,1)  # 起点坐标
end = (5,5)    # 终点坐标

# 四个方向，便于遍历相邻位置
directions = [(-1,0), (1,0), (0,-1), (0,1)]

# 以下变量用于DFS算法过程记录
visited = set()    # 标记已访问过的位置，防止重复与死循环
path = []          # 当前路径列表（递归过程中会回溯、添加和移除）
steps = []         # 路径快照列表，用于动画逐步展示

def dfs(pos):
    # 标记当前位置已访问，避免重复
    
    # 将当前位置加入路径
    
    # 记录当前路径，方便动画展示递归与回溯
      # 
    # 如果抵达终点，直接返回True表示找到路径
    if pos == end:
        return True
    # 按四个方向尝试下一步
    for d in directions:
        
        # 检查新位置在边界内、可走且还未访问
        
            
            
            # 递归访问新位置
            
                r            # 已找到则直接返回，防止多次回溯
    # 回溯阶段，移除最后一个点，同时记录
    
                   # 回溯后的快照（展示算法退回上一步）
    return False

dfs(start)  # 执行深度优先搜索算法，从起点开始

# -------------------------------
# 动画部分：用matplotlib逐帧展示递归与回溯思路
# ---------------------------------
fig, ax = plt.subplots()

def update(frame):
    ax.clear()
    ax.imshow(maze, cmap='binary')  # 显示迷宫为黑白图
    if frame < len(steps):
        current_path = steps[frame]
        if current_path:
            y, x = zip(*current_path)
            ax.plot(x, y, 'r-', linewidth=2)     # 路径用红线
            ax.plot(x[-1], y[-1], 'bo')          # 当前搜索位置高亮为蓝点
    ax.set_xticks([])
    ax.set_yticks([])

ani = FuncAnimation(fig, update, frames=len(steps), interval=200)  # 每200ms显示一帧
ani.save('dfs.gif', writer='pillow')  # 保存动画到本地文件

# 额外功能（可选）：base64编码生成字符串，便于网络传输或网页嵌入

import base64
with open('dfs.gif', 'rb') as f:
    print(base64.b64encode(f.read()).decode('utf-8'))


# =============================================================================
# 
# 架构与逻辑说明
# 算法部分与展示部分分离，便于维护和扩展。
# 
# 递归DFS采用了自动记录快照的方式，动画接口只需读取，并不干扰算法本身流程。
# 
# “面向对象”设计可进一步将DFS和动画抽象为独立类，如需扩展为多种迷宫或多种算法，可单独分离。
# 
# 重点注释了递归、判定、回溯、可视化等关键流程。
# =============================================================================
