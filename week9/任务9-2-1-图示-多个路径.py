#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Nov 19 23:03:35 2025

@author: harold
"""

import heapq
import matplotlib.pyplot as plt
import networkx as nx
import time

plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False


# 1. 构造复杂网络数据结构（多分叉，含换乘枢纽）
stations = [
    {"stand": "起点A", "latAndLon": (0,0)},
    {"stand": "B", "latAndLon": (1,1)},
    {"stand": "C", "latAndLon": (2,2)},
    {"stand": "换乘站X", "latAndLon": (3,1)},
    {"stand": "D", "latAndLon": (4,2)},
    {"stand": "E", "latAndLon": (5,2)},
    {"stand": "F", "latAndLon": (6,1)},
    {"stand": "终点Z", "latAndLon": (7,0)},
    # 分叉区新线路
    {"stand": "G", "latAndLon": (2,0)},
    {"stand": "H", "latAndLon": (4,0)},
]

# 构建多分支路线及换乘关系
subway_graph = dict()
positions = dict()
for s in stations:
    subway_graph[s["stand"]] = []
    positions[s["stand"]] = s["latAndLon"]

# 主线
subway_graph["起点A"].append(("B", 1.0))
subway_graph["B"].append(("起点A", 1.0))
subway_graph["B"].append(("C", 1.0))
subway_graph["C"].append(("B", 1.0))
subway_graph["C"].append(("换乘站X", 1.2))
subway_graph["换乘站X"].append(("C", 1.2))
subway_graph["换乘站X"].append(("D", 1.5))       # 换乘分叉A
subway_graph["D"].append(("换乘站X", 1.5))
subway_graph["D"].append(("E", 1.0))
subway_graph["E"].append(("D", 1.0))
subway_graph["E"].append(("F", 1.2))
subway_graph["F"].append(("E", 1.2))
subway_graph["F"].append(("终点Z", 1.2))
subway_graph["终点Z"].append(("F", 1.2))

# 另一条分叉线
subway_graph["C"].append(("G", 1.1))
subway_graph["G"].append(("C", 1.1))
subway_graph["G"].append(("H", 2.1))
subway_graph["H"].append(("G", 2.1))
subway_graph["H"].append(("终点Z", 1.0))
subway_graph["终点Z"].append(("H", 1.0))

# 增加一条直接换乘: 换乘站X可直接到终点Z，比主线短
subway_graph["换乘站X"].append(("终点Z", 2.5))
subway_graph["终点Z"].append(("换乘站X", 2.5))

def dijkstra_visual(graph, start, end, positions, pause_sec=2):
    # NetworkX用于可视化
    G = nx.Graph()
    for node, neighbors in graph.items():
        for neighbor, dist in neighbors:
            G.add_edge(node, neighbor, weight=dist)
    distance = {node: float('inf') for node in graph}
    previous = {node: None for node in graph}
    distance[start] = 0
    heap = [(0, start)]
    visited = set()
    all_queue_states = []
    step_nodes = []
    debug_steps = []

    while heap:
        queue_snapshot = [item[1] for item in heap]
        all_queue_states.append(queue_snapshot.copy())
        dist, current = heapq.heappop(heap)
        debug_steps.append(f"弹出节点: {current}, 队列剩余: {[item[1] for item in heap]}")
        if current == end:
            break
        if current in visited:
            continue
        visited.add(current)
        step_nodes.append(current)
        for neighbor, weight in graph[current]:
            new_dist = dist + weight
            if new_dist < distance[neighbor]:
                distance[neighbor] = new_dist
                previous[neighbor] = current
                heapq.heappush(heap, (new_dist, neighbor))

    # 路径回溯
    path = []
    node = end
    while node:
        path.append(node)
        node = previous[node]
    path.reverse()

    # 动态画图并显示队列变化
    for step, queue_nodes in enumerate(all_queue_states):
        plt.figure(figsize=(10, 6))
        plt.title(f'Dijkstra第{step}步：优先队列:{queue_nodes}')
        nx.draw(G, pos=positions, node_color='lightgray', edge_color='gray', with_labels=True)
        nx.draw_networkx_nodes(G, pos=positions, nodelist=queue_nodes, node_color='orange', label='优先队列')
        nx.draw_networkx_nodes(G, pos=positions, nodelist=step_nodes[:step], node_color='dodgerblue', label='已访问', alpha=0.6)
        if len(path) > 1:
            nx.draw_networkx_edges(G, pos=positions, edgelist=list(zip(path, path[1:])), width=4, edge_color='red')
        plt.legend(['优先队列', '已访问'])
        plt.show()
        time.sleep(pause_sec)
        print(debug_steps[step])
    print(f"最短距离: {distance[end]} 公里")
    print("线路:", " → ".join(path))
    return distance[end], path

# 演示复杂多分叉+换乘场景

dijkstra_visual(subway_graph, "起点A", "终点Z", positions, pause_sec=2)
