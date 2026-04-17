#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Nov 19 22:33:50 2025

@author: harold
"""

import json
import heapq
import matplotlib.pyplot as plt
import networkx as nx

# 加载地铁数据，只用1号线为例
with open('datas.json', encoding='utf-8') as f:
    data = json.load(f)
stations = data['1号线']

# 构建图结构与坐标映射
subway_graph = dict()
positions = dict()
for i, station in enumerate(stations):
    name = station['stand']
    lat, lon = map(float, station['latAndLon'].split(','))
    positions[name] = (lon, lat)  # 图绘制用，经纬度
    subway_graph.setdefault(name, [])
    if i > 0 and 'lastDistance' in station:
        prev_name = stations[i-1]['stand']
        dist = station['lastDistance']
        subway_graph[name].append((prev_name, dist))
        subway_graph[prev_name].append((name, dist))

def dijkstra_visual(graph, start, end, positions):
    # 构建NetworkX图便于画图
    G = nx.Graph()
    for node, neighbors in graph.items():
        for neighbor, dist in neighbors:
            G.add_edge(node, neighbor, weight=dist)
    # 初始化
    distance = {node: float('inf') for node in graph}
    previous = {node: None for node in graph}
    distance[start] = 0
    heap = [(0, start)]
    visited = set()
    all_queue_states = []  # 每步记录当前优先队列
    step_nodes = []        # 记录访问节点序列

    while heap:
        # 记录当前优先队列状态
        queue_snapshot = [item[1] for item in heap]
        all_queue_states.append(queue_snapshot.copy())
        dist, current = heapq.heappop(heap)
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
    # 动态画图
    for step, queue_nodes in enumerate(all_queue_states):
        plt.figure(figsize=(11,7))
        plt.title(f'Dijkstra第{step}步：优先队列中的节点：{queue_nodes}')
        # 绘制所有站点与连线
        nx.draw(G, pos=positions, node_color='lightgray', edge_color='gray', with_labels=True)
        # 高亮优先队列节点
        nx.draw_networkx_nodes(G, pos=positions, nodelist=queue_nodes, node_color='orange', label='优先队列')
        # 高亮已访问站点（逐步呈现贪心决策）
        nx.draw_networkx_nodes(G, pos=positions, nodelist=step_nodes[:step], node_color='dodgerblue', label='已访问', alpha=0.6)
        # 高亮当前终点路径
        if len(path) > 1:
            nx.draw_networkx_edges(G, pos=positions, edgelist=list(zip(path, path[1:])), width=4, edge_color='red')
        plt.legend(['优先队列', '已访问'])
        plt.show()
    print(f"最短距离: {distance[end]} 公里")
    print("线路:", " → ".join(path))
    return distance[end], path

# 示例：动态展示“罗湖”到“机场东”算法决策
dijkstra_visual(subway_graph, '罗湖', '机场东', positions)
