# -*- coding: utf-8 -*-
"""
Created on Fri Aug 21 09:38:26 2025

@author: Administrator
"""

import numpy as np
import matplotlib.pyplot as plt
import heapq
import time

# ---------- 1. 室内激光雷达建图（固定障碍） ----------
map_size = 10
grid = np.zeros((map_size, map_size), dtype=int)
# 人工设几个确定的障碍块
grid[2:4, 2:4] = 1
grid[6:9, 5] = 1
grid[5, 7:9] = 1
# 避免起点、终点被障碍覆盖
robot_start = (0, 0)
target_goal = (9, 9)

# ---------- 2. 室内地图转图结构 ----------
def neighbors(pos, grid):
    dirs = [(-1,0), (1,0), (0,-1), (0,1)]
    for dx, dy in dirs:
        nx, ny = pos[0]+dx, pos[1]+dy
        if 0 <= nx < grid.shape[1] and 0 <= ny < grid.shape[0]:
            if grid[ny, nx] == 0:
                yield (nx, ny)

def grid_to_graph(grid):
    graph = dict()
    for y in range(grid.shape[0]):
        for x in range(grid.shape[1]):
            if grid[y, x] == 0:
                node = (x, y)
                graph[node] = []
                for nb in neighbors(node, grid):
                    graph[node].append((nb, 1))
    return graph

graph = grid_to_graph(grid)

# ---------- 3. Dijkstra路径规划 + 全过程可视化 ----------
def dijkstra_path(graph, start, goal, grid, pause_sec=0.3):
    distance = {node: float('inf') for node in graph}
    previous = {node: None for node in graph}
    distance[start] = 0
    heap = [(0, start)]
    visited = set()
    step = 0

    # 开启交互模式，确保动态刷新
    plt.ion()
    fig, ax = plt.subplots(figsize=(6, 6))
    found = False

    # --- 阶段一：Dijkstra 搜索过程动画 ---
    while heap:
        dist, current = heapq.heappop(heap)
        if current == goal:
            found = True
            break
        if current in visited:
            continue
        visited.add(current)
        
        # 松弛
        for neighbor, cost in graph[current]:
            new_dist = dist + cost
            if new_dist < distance[neighbor]:
                distance[neighbor] = new_dist
                previous[neighbor] = current
                heapq.heappush(heap, (new_dist, neighbor))

        # 可视化：每步访问显示（为了演示效果，可以每隔几步刷一次，这里每步刷）
        ax.clear()
        ax.imshow(grid, cmap='gray_r')
        vx, vy = zip(*visited) if visited else ([], [])
        ax.scatter(vx, vy, c='blue', s=40, label='已访问')
        ax.scatter([current[0]], [current[1]], c='red', s=80, marker='s', label='当前')
        ax.scatter([start[0]], [start[1]], c='green', s=80, label='起点')
        ax.scatter([goal[0]], [goal[1]], c='purple', s=80, label='目标')
        ax.set_title(f"Dijkstra搜索中... 步数:{step}")
        ax.set_xlim(-0.5, map_size-0.5)
        ax.set_ylim(-0.5, map_size-0.5)
        # 保持坐标轴比例一致，防止格子变形
        ax.set_aspect('equal')
        ax.legend(loc='upper right', fontsize='small')
        plt.draw()
        plt.pause(0.05) # 搜索过程稍微快一点
        step += 1

    # --- 路径回溯 ---
    path = []
    p = goal if found else None
    while p:
        path.append(p)
        p = previous[p]
    path.reverse()
    print("最优路径:", path)
    
    if not found:
        print("目标不可达！")
        plt.ioff()
        plt.show()
        return path

    print(f"规划完成！准备开始路径跟踪演示... (共 {len(path)} 步)")
    time.sleep(1.0) # 停顿一下，提示搜索结束，开始跟踪

    # --- 阶段二：机器人路径跟踪动画---
    # 确保此时路径不为空且大于1
    if len(path) > 1:
        for k in range(len(path)):
            ax.clear()
            ax.imshow(grid, cmap='gray_r')
            
            # 画出从起点到当前步的轨迹
            px, py = zip(*path[:k+1])
            ax.plot(px, py, 'r-o', linewidth=3, markersize=8, label='历史轨迹')
            
            # 画出当前机器人位置（最新的一点）
            cur_x, cur_y = path[k]
            ax.scatter([cur_x], [cur_y], c='red', s=150, marker='*', label='机器人')

            # 始终显示起点和终点
            ax.scatter([start[0]], [start[1]], c='green', s=80, label='起点')
            ax.scatter([goal[0]], [goal[1]], c='purple', s=80, label='目标')

            ax.set_title(f"机器人导航中... 进度: {k}/{len(path)-1}")
            ax.set_xlim(-0.5, map_size-0.5)
            ax.set_ylim(-0.5, map_size-0.5)
            ax.set_aspect('equal')
            ax.legend(loc='upper right', fontsize='small')
            
            plt.draw()
            plt.pause(pause_sec)  # 关键：强制刷新并等待，形成动画帧

    # 动画结束，关闭交互模式，阻塞显示最终结果
    plt.ioff()
    print("演示结束。")
    plt.show() # 保持窗口不关闭
    return path

# ---------- 4. 主流程调用 ----------
if grid[robot_start[1], robot_start[0]] == 1 or grid[target_goal[1], target_goal[0]] == 1:
    print("起点/终点在障碍上，请重新设置！")
else:
    dijkstra_path(graph, robot_start, target_goal, grid, pause_sec=0.5)
