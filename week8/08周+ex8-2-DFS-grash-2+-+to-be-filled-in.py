# -*- coding: utf-8 -*-
"""
Created on Sat Nov 15 12:02:25 2025

@author: Administrator
"""

# -*- coding: utf-8 -*-
"""
Created on Sat Aug 15 10:40:58 2025

@author: Administrator

展示面向对象方式实现通用图结构 DFS遍历及可视化，
同时强调类的设计思想和算法流程。
"""

import matplotlib.pyplot as plt

class GraphVisualizer:
    def __init__(self, adjacency_list, pos=None):
        """
        初始化图对象，每个实例对应一个具体的图结构。
        :param adjacency_list: dict，邻接表记录所有节点的连接关系（核心结构，易于扩展）
        :param pos: dict，节点坐标布局（使得绘制出来的图具有清晰层次，便于观察）
        """

        self.adjacency_list = adjacency_list        
        # 如果传入了坐标，则采用，否则应用默认坐标，保证所有节点都能被正确展示
        
        if pos is not None:
            self.pos = pos
        else:
            self.pos = {
                1: (0, 0),
                2: (-1, -1),
                3: (1, -1),
                4: (0.5, -2),
                5: (1.5, -2)
            }

    def draw(self):
        """
        用matplotlib手动画出全部节点和连线。
        此方法体现了算法与可视化的结合，也便于后期功能扩展（如动画、颜色高亮等）。
        """
        plt.figure()
        #  请用for循环遍历邻接表，绘制每条边。依次绘制每对连接（边），保证图结构直观可见
        for node, neighbors in self.adjacency_list.items():
            for neighbor in neighbors:
                x1 , y1 = self.pos[node]
                x2 , y2 = self.pos[neighbor]
                plt.plot([x1, x2], [y1, y2], 'b-', linewidth=2)
        
                                                               # 使用线连接节点
        # 接下来绘制节点本身及编号，辅助定位
        for node, (x, y) in self.pos.items():
            plt.plot(x, y, 'o', color='skyblue', markersize=18)  # 节点圆点
            plt.text(x, y, str(node), fontsize=14, ha='center', va='center')  # 节点编号
        plt.axis('off')
        plt.title('图结构示意')
        plt.show()

    def dfs(self, start, visited=None, order=None, depth=0):
        """
        通用 DFS 递归遍历，实现图结构的深度优先访问，突出核心递归和回溯思想。

        :param start: 起始节点
        :param visited: 已访问节点集合，避免重复访问（防止死循环，支持一般图结构）
        :param order: 节点访问顺序，用于算法结果复盘和调试 用 order 
                       列表依次记录DFS的访问轨迹，为算法复现、调试及结果输出提供依据（比如最终生成遍历序列）。
                       这也是在递归调用的每一次进入前，把“节点信息”压入栈结构的本质体现。
        :param depth: 递归深度，帮助标识当前递归的层级（打印递归过程）
        """
        if visited is None:
            visited = set()  # 使用集合高效查重
        if order is None:
            order = []
            visited.add(start)  # 标记节点已访问
            order.append(start)      # 记录当前访问顺序
        print("--" * depth + f"进入节点: {start}")  # 用递归深度展示算法栈的变化

#          # 对所有相邻节点递归调用DFS
#           理解要点：
#                   递归调用的前提是“邻居尚未被访问”，再次体现了去重的必要性。
# 
#                   这部分的“if”是递归的“分支剪枝”——只对未访问邻居递归，保证每个节点只访问一次，也就是DFS的“深度优先”的核心控制点！
# 
#                    depth + 1 辅助打印递归深度，从“输出”感知递归的栈式变化。
# 
#                    DFS本质上每次递归新的节点，再将其所有子节点（邻居）按深度继续递归，直到所有路径走完或遇到无更多可走节点时才返回上一层。
        for neighbor in self.adjacency_list[start]:
            if neighbor not in visited:
                visited.add(neighbor)  # 递归调用前，标记节点已访问
                order.append(neighbor)  # 递归调用前，记录当前访问顺序
                self.dfs(neighbor, visited, order, depth + 1)



        print("--" * depth + f"离开节点: {start}")  # 离开节点时标记回溯（理解递归终止条件）
        return order

# 具体的图结构与可视化布局，便于调试
adj_list = {
    1: [2, 3],
    2: [],
    3: [4, 5],
    4: [],
    5: []
}
# 节点位置字典，确保绘图美观清楚
pos = {
    1: (0, 0),
    2: (-1, -1),
    3: (1, -1),
    4: (0.5, -2),
    5: (1.5, -2)
}

# 构建图对象，图是一个实例，可以扩展多个功能
graph = GraphVisualizer(adj_list, pos)
graph.draw()                # 首先绘制图结构，直观理解节点关系
visit_order = graph.dfs(1)  # 执行DFS遍历，观察节点访问和递归过程
print("最终访问顺序:", visit_order)

# =============================================================================
# 
# 思考数据结构设计，如何实现图的存储与布局。****
# 
# 理解递归调用的条件、访问记录方式和去重的必要性。****
# 
# 熟悉面向对象编程，每个方法职责分明，可扩展性强。
# 
# 锻炼根据注释和接口信息补充核心算法，对结构和流程有更深刻体验。
# =============================================================================
