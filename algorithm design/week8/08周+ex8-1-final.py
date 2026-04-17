# -*- coding: utf-8 -*-
"""
Created on Aug 9 13:23:48 2025

@author: Administrator
"""

# -*- coding: utf-8 -*-
"""
图的五种存储结构演示
理解重点：为什么需要不同的存储结构？各自的优缺点是什么？
"""
# =============================================================================
# 
# ┌─────────────────────────────────────────────────────────────────────┐
# │                        应用层 (Application Layer)                    │
# │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐           │
# │  │最短路径  │  │最小生成树│  │拓扑排序  │  │社交网络  │  ...       │
# │  │Dijkstra  │  │Kruskal   │  │TopSort   │  │推荐算法  │           │
# │  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘           │
# └───────┼─────────────┼─────────────┼─────────────┼──────────────────┘
#         │             │             │             │
#         └─────────────┴─────────────┴─────────────┘
#                             ▼
# ┌─────────────────────────────────────────────────────────────────────┐
# │                    抽象接口层 (Abstract Interface)                    │
# │                                                                       │
# │  ┌────────────────────────────────────────────────────────────────┐ │
# │  │         GraphStorageInterface (图存储接口)                      │ │
# │  │  - add_vertex(v)          // 添加顶点                          │ │
# │  │  - add_edge(u, v, w)      // 添加边                            │ │
# │  │  - get_neighbors(v)       // 获取邻居                          │ │
# │  │  - has_edge(u, v)         // 判断边存在                        │ │
# │  │  - display()              // 展示结构                          │ │
# │  └────────────────────────────────────────────────────────────────┘ │
# └───────────────────────────────────────────┬───────────────────────────┘
#                                             │
#             ┌───────────────┬───────────────┼───────────────┬──────────┐
#             ▼               ▼               ▼               ▼          ▼
# ┌─────────────────────────────────────────────────────────────────────┐
# │                   实现层 (Implementation Layer)                       │
# │                                                                       │
# │ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐   │
# │ │ 邻接矩阵     │ │ 邻接表       │ │ 十字链表     │ │ 邻接多重表   │   │
# │ │ Adjacency   │ │ Adjacency   │ │ Orthogonal  │ │ Adjacency   │   │
# │ │ Matrix      │ │ List        │ │ List        │ │ Multilist   │   │
# │ │             │ │             │ │             │ │             │   │
# │ │ 场景：      │ │ 场景：      │ │ 场景：      │ │ 场景：      │   │
# │ │ - 稠密图    │ │ - 稀疏图    │ │ - 有向图    │ │ - 无向图    │   │
# │ │ - 快速查边  │ │ - 图遍历    │ │ - 入度出度  │ │ - 边操作    │   │
# │ │             │ │ - DFS/BFS   │ │ - 度计算    │ │ - 边删除    │   │
# │ └──────┬──────┘ └──────┬──────┘ └──────┬──────┘ └──────┬──────┘   │
# │        │               │               │               │           │
# │        │               │               │               │           │
# │ ┌──────┴──────────────────────────────────────────────┴──────┐   │
# │ │                   边集数组 (Edge Set Array)                 │   │
# │ │                      场景：Kruskal算法                      │   │
# │ └─────────────────────────────────────────────────────────────┘   │
# └───────────────────────────────────────┬───────────────────────────┘
#                                         ▼
# ┌─────────────────────────────────────────────────────────────────────┐
# │                  数据结构层 (Data Structure Layer)                   │
# │                                                                       │
# │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐           │
# │  │ 2D Array │  │Dictionary│  │LinkedList│  │  Class   │           │
# │  │ 二维数组 │  │  字典    │  │  链表    │  │  对象    │           │
# │  └──────────┘  └──────────┘  └──────────┘  └──────────┘           │
# │                                                                       │
# │     空间复杂度：O(V²)     O(V+E)        O(V+E)       O(V+E)         │
# └─────────────────────────────────────────────────────────────────────┘
# 
# =============================================================================


# =============================================================================
# 
# 分层架构思想 (Layered Architecture) 
# 为什么要分层？
# 
# 关注点分离：每层只关心自己的职责
# 
# 应用层：只关心"做什么"（算法逻辑）
# 
# 实现层：只关心"怎么做"（存储策略）
# 
# 数据层：只关心"用什么存"（底层结构）
# 
# 理解"高内聚、低耦合"的架构原则
# =============================================================================



# =============================================================================
# 
# 
# CTO视角的架构决策：
# 
# 创业公司（资源有限）：选邻接表，节省服务器内存成本
# 
# 金融系统（查询为王）：选邻接矩阵，毫秒级响应优先
# 
# 社交网络（图稀疏）：选邻接表，用户关系是稀疏图
# 
# 路由算法（图稠密）：选邻接矩阵，城市间道路是稠密图
# 
# 
# 
# =============================================================================



# =============================================================================
# 
# 演化式架构 (Evolutionary Architecture)
# 架构不是一次性设计完的，而是逐步演化的：
# 
# 第1阶段：MVP（最小可行产品）
# └─ 只实现邻接表（最通用）
# 
# 第2阶段：性能优化
# └─ 发现查询慢 → 添加邻接矩阵选项
# 
# 第3阶段：功能扩展
# └─ 需要统计入度 → 引入十字链表
# 
# 第4阶段：算法适配
# └─ 实现Kruskal → 添加边集数组
# 
# 第5阶段：边操作优化
# └─ 边删除频繁 → 引入邻接多重表
# 
# 
# 
# =============================================================================



import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyArrowPatch
import numpy as np

# ========== 🔧 配置中文字体 ==========
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'STHeiti', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False  # 解决负号'-'显示为方块的问题
# ============================================


# ==================== 1. 邻接矩阵可视化 ====================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

# 左侧：绘制一个简单的有向图
ax1.set_xlim(0, 10)
ax1.set_ylim(0, 10)
ax1.axis('off')
ax1.set_title('原图 (Directed Graph)', fontsize=14, fontweight='bold')

# 定义节点位置（5个顶点）
nodes = {
    'A': (2, 7),
    'B': (5, 8),
    'C': (8, 7),
    'D': (2, 3),
    'E': (8, 3)
}

# 先画边（箭头），这样节点可以覆盖在边上面
edges = [('A', 'B'), ('A', 'D'), ('B', 'C'), ('B', 'E'), ('C', 'E'), ('D', 'E')]
for start, end in edges:
    x1, y1 = nodes[start]
    x2, y2 = nodes[end]
    # 创建带箭头的边，表示有向图
    arrow = FancyArrowPatch((x1, y1), (x2, y2),
                          arrowstyle='->', mutation_scale=20,
                          color='gray', linewidth=2, alpha=0.7)
    ax1.add_patch(arrow)

# 画节点（用圆圈表示）
for node, (x, y) in nodes.items():
    circle = plt.Circle((x, y), 0.5, color='lightblue', ec='black', linewidth=2, zorder=10)
    ax1.add_patch(circle)
    ax1.text(x, y, node, ha='center', va='center', fontsize=14, fontweight='bold', zorder=11)

# 右侧：展示邻接矩阵表示
ax2.axis('off')
ax2.set_xlim(0, 10)
ax2.set_ylim(0, 10)
ax2.set_title('邻接矩阵存储', fontsize=14, fontweight='bold')

# 邻接矩阵数据：行表示起点，列表示终点，1表示有边，0表示无边
matrix_data = [
    ['', 'A', 'B', 'C', 'D', 'E'],
    ['A', '0', '1', '0', '1', '0'],  # A -> B, A -> D
    ['B', '0', '0', '1', '0', '1'],  # B -> C, B -> E
    ['C', '0', '0', '0', '0', '1'],  # C -> E
    ['D', '0', '0', '0', '0', '1'],  # D -> E
    ['E', '0', '0', '0', '0', '0']   # E 没有出边
]

# 绘制矩阵表格
cell_width = 1.2
cell_height = 1
start_x = 2
start_y = 7

for i, row in enumerate(matrix_data):
    for j, val in enumerate(row):
        x = start_x + j * cell_width
        y = start_y - i * cell_height
        
        # 表头单元格（灰色背景）
        if i == 0 or j == 0:
            rect = plt.Rectangle((x, y), cell_width, cell_height, 
                                fill=True, facecolor='lightgray', 
                                edgecolor='black', linewidth=1.5)
            fontweight = 'bold'
            
        # 有边的单元格（绿色背景，值为1）
        elif val == '1':
            rect = plt.Rectangle((x, y), cell_width, cell_height, 
                                fill=True, facecolor='lightgreen', 
                                edgecolor='black', linewidth=1)
            fontweight = 'normal'
        # 无边的单元格（白色背景，值为0）
        else:
            rect = plt.Rectangle((x, y), cell_width, cell_height, 
                                fill=True, facecolor='white', 
                                edgecolor='black', linewidth=1)
            fontweight = 'normal'
            
        ax2.add_patch(rect)
        ax2.text(x + cell_width/2, y + cell_height/2, val, 
                ha='center', va='center', fontsize=11, fontweight=fontweight)

plt.tight_layout()
plt.savefig('graph_adjacency_matrix.png', dpi=150, bbox_inches='tight')
print("✓ 邻接矩阵可视化已生成")
plt.close()


# ==================== 1. 邻接矩阵代码实现 ====================
print("=" * 60)
print("1: 邻接矩阵 (Adjacency Matrix)")
print("=" * 60)
print("特点：最直观，像'乘法表'一样简单\n")

class AdjacencyMatrix:
    """
    邻接矩阵：使用二维数组存储图
    
    核心思想：用一个 V×V 的二维数组表示图，其中 V 是顶点数
    - graph[i][j] = 1 表示从顶点 i 到顶点 j 有边
    - graph[i][j] = 0 表示从顶点 i 到顶点 j 无边
    
    类比：像学生成绩表，行是学生，列是科目，交叉点是成绩
    """
    
    def __init__(self, vertices):
        self.V = vertices  # 顶点总数
        # 核心：创建 V×V 的二维数组，初始化为0（表示没有边）
        # 这是邻接矩阵最关键的数据结构
        self.graph = [[0] * vertices for _ in range(vertices)]
        self.vertex_names = {}  # 顶点编号到名称的映射（方便显示）
    
    def add_vertex_name(self, index, name):
        """
        给顶点编号添加名称
        例如：0 -> 'A', 1 -> 'B'
        """
        self.vertex_names[index] = name
    
    def add_edge(self, u, v, weight=1):
        """
        添加边：从顶点u到顶点v
        
        关键操作：graph[u][v] = weight
        - 对于有向图：只设置 graph[u][v]
        - 对于无向图：需要同时设置 graph[u][v] 和 graph[v][u]
        
        时间复杂度：O(1) - 这是邻接矩阵的优势！
        """
        self.graph[u][v] = weight
    
    def display(self):
        """显示邻接矩阵（方便观察结构）"""
        print("\n邻接矩阵表示：")
        
        # 打印表头（列标签）
        print("     ", end="")
        for i in range(self.V):
            name = self.vertex_names.get(i, str(i))
            print(f"{name:>4}", end="")
        print()
        
        # 打印矩阵内容
        for i in range(self.V):
            name = self.vertex_names.get(i, str(i))
            print(f"{name:>4} ", end="")
            for j in range(self.V):
                print(f"{self.graph[i][j]:>4}", end="")
            print()
    
    def get_neighbors(self, vertex):
        """
        获取顶点的所有邻居
        
        方法：遍历该顶点对应的行，找到所有值不为0的列
        时间复杂度：O(V) - 需要检查整行
        """
        neighbors = []
        for i in range(self.V):
            if self.graph[vertex][i] != 0:  # 如果有边
                neighbors.append(i)
        return neighbors

# 创建示例图
g = AdjacencyMatrix(5)

# 添加顶点名称
vertices = ['A', 'B', 'C', 'D', 'E']
for i, name in enumerate(vertices):
    g.add_vertex_name(i, name)

# 添加边（根据图片中的示例）
g.add_edge(0, 1)  # A -> B
g.add_edge(0, 3)  # A -> D
g.add_edge(1, 2)  # B -> C
g.add_edge(1, 4)  # B -> E
g.add_edge(2, 4)  # C -> E
g.add_edge(3, 4)  # D -> E

g.display()

print("\n查询示例：")
print(f"顶点 B(1) 的邻居: {[vertices[i] for i in g.get_neighbors(1)]}")
print(f"A到B有边吗? {'有' if g.graph[0][1] else '无'}")

print("\n✅ 优点：通用性强，查询两点是否有边 O(1) 时间")
print("❌ 缺点：空间需求大 O(V²)，稀疏图浪费空间\n")


# ==================== 2. 邻接表实现 ====================
print("=" * 60)
print("2: 邻接表 (Adjacency List)")
print("=" * 60)
print("特点：最实用，像'通讯录'一样，只记录有联系的人\n")

class AdjacencyList:
    """
    邻接表：使用链表/列表存储图
    
    核心思想：每个顶点维护一个列表，只存储它的邻居
    - 类比：微信通讯录，每个人只记录自己的好友
    - 对比邻接矩阵：不记录"没有关系"的信息，节省空间
    
    数据结构：字典 + 列表
    {
        'A': [(B, 权重), (D, 权重)],  # A的邻居是B和D
        'B': [(C, 权重), (E, 权重)],  # B的邻居是C和E
        ...
    }
    """
    
    def __init__(self):
        # 核心数据结构：字典存储邻接表
        # key: 顶点名称
        # value: 该顶点的邻居列表 [(邻居, 权重), ...]
        self.graph = {}
    
    def add_vertex(self, vertex):
        """
        添加顶点
        初始化时，该顶点的邻居列表为空
        """
        if vertex not in self.graph:
            self.graph[vertex] = []
    
    def add_edge(self, u, v, weight=1):
        """
        添加边：从u到v
        
        关键操作：在 u 的邻居列表中添加 (v, weight)
        
        注意：
        - 有向图：只在 u 的列表中添加 v
        - 无向图：需要在 u 和 v 的列表中互相添加
        
        时间复杂度：O(1) - 在列表末尾添加元素
        """
        if u not in self.graph:
            self.add_vertex(u)
        if v not in self.graph:
            self.add_vertex(v)
        
        # 存储 (邻居, 权重) 元组
        # 这样可以同时记录边的目标顶点和权重
        self.graph[u].append((v, weight))
    
    def display(self):
        """显示邻接表（清晰展示每个顶点的邻居）"""
        print("\n邻接表表示：")
        for vertex in sorted(self.graph.keys()):
            # 格式化输出：A: B(1) -> D(1)
            neighbors = ' -> '.join([f"{n}({w})" for n, w in self.graph[vertex]])
            if neighbors:
                print(f"{vertex}: {neighbors}")
            else:
                print(f"{vertex}: (无出边)")
    
    def get_neighbors(self, vertex):
        """
        获取顶点的所有邻居
        
        时间复杂度：O(1) - 直接返回列表
        这比邻接矩阵的 O(V) 更高效！
        """
        return [n for n, w in self.graph.get(vertex, [])]
    
    def has_edge(self, u, v):
        """
        检查是否存在边 u->v
        
        方法：在 u 的邻居列表中查找 v
        时间复杂度：O(度数) - 需要遍历邻居列表
        """
        if u in self.graph:
            return any(neighbor == v for neighbor, _ in self.graph[u])
        return False

# 创建示例图
g = AdjacencyList()

# 添加边（会自动创建顶点）
edges = [('A', 'B'), ('A', 'D'), ('B', 'C'), ('B', 'E'), 
         ('C', 'E'), ('D', 'E')]

for u, v in edges:
    g.add_edge(u, v)

g.display()

print("\n查询示例：")
print(f"顶点 B 的邻居: {g.get_neighbors('B')}")
print(f"A到B有边吗? {'有' if g.has_edge('A', 'B') else '无'}")

print("\n✅ 优点：节省空间 O(V+E)，适合稀疏图")
print("❌ 缺点：对有向图，无法快速获得入度\n")

# 可视化邻接表结构
fig, ax = plt.subplots(figsize=(12, 6))
ax.set_xlim(0, 12)
ax.set_ylim(0, 6)
ax.axis('off')
ax.set_title('邻接表存储结构', fontsize=16, fontweight='bold', pad=20)

# 绘制邻接表：左侧顶点，右侧邻居链表
vertices_list = ['A', 'B', 'C', 'D', 'E']
y_positions = [5, 4, 3, 2, 1]

for i, vertex in enumerate(vertices_list):
    y = y_positions[i]
    
    # 画顶点框（红色表示这是主顶点）
    rect = patches.FancyBboxPatch((0.5, y-0.3), 0.8, 0.6, 
                                  boxstyle="round,pad=0.05",
                                  facecolor='lightcoral', 
                                  edgecolor='black', linewidth=2)
    ax.add_patch(rect)
    ax.text(0.9, y, vertex, ha='center', va='center', 
           fontsize=12, fontweight='bold')
    
    # 画邻居节点（蓝色表示这些是邻居）
    neighbors = g.get_neighbors(vertex)
    for j, neighbor in enumerate(neighbors):
        x = 2.5 + j * 1.5
        
        # 画箭头（从顶点指向邻居）
        arrow = FancyArrowPatch((1.5, y), (x-0.4, y),
                              arrowstyle='->', mutation_scale=15,
                              color='gray', linewidth=1.5)
        ax.add_patch(arrow)
        
        # 画邻居框
        rect = patches.FancyBboxPatch((x-0.4, y-0.3), 0.8, 0.6,
                                     boxstyle="round,pad=0.05",
                                     facecolor='lightblue',
                                     edgecolor='black', linewidth=1.5)
        ax.add_patch(rect)
        ax.text(x, y, neighbor, ha='center', va='center', 
               fontsize=11, fontweight='bold')

plt.tight_layout()
plt.savefig('graph_adjacency_list.png', dpi=150, bbox_inches='tight')
print("✓ 邻接表可视化已生成")
plt.close()


# ==================== 3. 十字链表实现 ====================
print("=" * 60)
print("3:十字链表 (Orthogonal List)")
print("=" * 60)
print("特点：专为有向图设计，既能找'我指向谁'，也能找'谁指向我'\n")

class EdgeNode:
    """
    边节点（十字链表的核心）
    
    关键设计：一个边节点包含4个指针
    1. tail: 弧尾（起点）
    2. head: 弧头（终点）
    3. next_tail: 指向下一条"相同起点"的边
    4. next_head: 指向下一条"相同终点"的边
    
    为什么需要4个指针？
    - next_tail: 让我们能快速找到"A还指向谁"（出边链表）
    - next_head: 让我们能快速找到"谁还指向B"（入边链表）
    """
    def __init__(self, tail, head, next_tail=None, next_head=None):
        self.tail = tail  # 弧尾（起点）
        self.head = head  # 弧头（终点）
        self.next_tail = next_tail  # 下一条相同弧尾的边
        self.next_head = next_head  # 下一条相同弧头的边

class VertexNode:
    """
    顶点节点
    
    关键设计：每个顶点维护两个链表头指针
    - first_out: 第一条出边（我指向别人）
    - first_in: 第一条入边（别人指向我）
    """
    def __init__(self, data):
        self.data = data
        self.first_out = None  # 第一条出边
        self.first_in = None   # 第一条入边

class OrthogonalList:
    """
    十字链表：有向图的专属存储结构
    
    为什么叫"十字"？
    - 每条边同时在两个链表中：出边链表和入边链表
    - 像十字路口，可以向两个方向移动
    
    优势：
    - 快速查询出度（遍历出边链表）
    - 快速查询入度（遍历入边链表）
    - 邻接表只能查出度，查入度需要遍历整个图！
    """
    
    def __init__(self):
        self.vertices = {}  # 顶点字典
    
    def add_vertex(self, vertex):
        """添加顶点"""
        if vertex not in self.vertices:
            self.vertices[vertex] = VertexNode(vertex)
    
    def add_edge(self, tail, head):
        """
        添加边：从tail到head
        
        关键步骤：
        1. 创建新边节点
        2. 插入到tail的出边链表（头插法）
        3. 插入到head的入边链表（头插法）
        
        为什么用头插法？
        - 时间复杂度O(1)，不需要遍历到链表末尾
        """
        # 确保顶点存在
        self.add_vertex(tail)
        self.add_vertex(head)
        
        # 创建新边节点
        new_edge = EdgeNode(tail, head)
        
        # 步骤1：插入到tail的出边链表
        # 新边的next_tail指向原来的第一条出边
        tail_vertex = self.vertices[tail]
        new_edge.next_tail = tail_vertex.first_out
        tail_vertex.first_out = new_edge  # 新边成为第一条出边
        
        # 步骤2：插入到head的入边链表
        # 新边的next_head指向原来的第一条入边
        head_vertex = self.vertices[head]
        new_edge.next_head = head_vertex.first_in
        head_vertex.first_in = new_edge  # 新边成为第一条入边
    
    def get_out_degree(self, vertex):
        """
        获取出度（有多少条边从这个顶点出发）
        
        方法：遍历出边链表，数边的数量
        时间复杂度：O(出度) - 只需遍历出边
        """
        if vertex not in self.vertices:
            return 0
        count = 0
        edge = self.vertices[vertex].first_out
        while edge:
            count += 1
            edge = edge.next_tail  # 沿着出边链表移动
        return count
    
    def get_in_degree(self, vertex):
        """
        获取入度（有多少条边指向这个顶点）
        
        方法：遍历入边链表，数边的数量
        时间复杂度：O(入度) - 只需遍历入边
        
        这是十字链表相比邻接表的关键优势！
        """
        if vertex not in self.vertices:
            return 0
        count = 0
        edge = self.vertices[vertex].first_in
        while edge:
            count += 1
            edge = edge.next_head  # 沿着入边链表移动
        return count
    
    def get_out_neighbors(self, vertex):
        """获取所有出边邻居（我指向谁）"""
        if vertex not in self.vertices:
            return []
        neighbors = []
        edge = self.vertices[vertex].first_out
        while edge:
            neighbors.append(edge.head)  # 收集终点
            edge = edge.next_tail
        return neighbors
    
    def get_in_neighbors(self, vertex):
        """获取所有入边邻居（谁指向我）"""
        if vertex not in self.vertices:
            return []
        neighbors = []
        edge = self.vertices[vertex].first_in
        while edge:
            neighbors.append(edge.tail)  # 收集起点
            edge = edge.next_head
        return neighbors
    
    def display(self):
        """显示图的结构（同时显示出边和入边）"""
        print("\n十字链表表示：")
        for vertex in sorted(self.vertices.keys()):
            out_neighbors = self.get_out_neighbors(vertex)
            in_neighbors = self.get_in_neighbors(vertex)
            
            print(f"\n顶点 {vertex}:")
            print(f"  出边 → {out_neighbors if out_neighbors else '无'}")
            print(f"  入边 ← {in_neighbors if in_neighbors else '无'}")

# 创建示例图
g_ortho = OrthogonalList()

# 添加边
edges = [('A', 'B'), ('A', 'D'), ('B', 'C'), ('B', 'E'), 
         ('C', 'E'), ('D', 'E')]

for tail, head in edges:
    g_ortho.add_edge(tail, head)

g_ortho.display()

print("\n查询示例：")
print(f"顶点 E 的入度: {g_ortho.get_in_degree('E')}")
print(f"顶点 E 的出度: {g_ortho.get_out_degree('E')}")
print(f"谁指向 E? {g_ortho.get_in_neighbors('E')}")
print(f"B 指向谁? {g_ortho.get_out_neighbors('B')}")

print("\n✅ 优点：对有向图，能快速获得出度和入度")
print("❌ 缺点：实现复杂，节点指针较多\n")


# ==================== 4. 邻接多重表实现 ====================
print("=" * 60)
print("4: 邻接多重表 (Adjacency Multilist)")
print("=" * 60)
print("特点：专为无向图设计，一条边只存储一次\n")

class EdgeNodeMulti:
    """
    边节点（多重表）
    
    关键设计：一条边同时属于两个顶点的边链表
    - 传统邻接表：A-B边需要存储两次（A的列表 + B的列表）
    - 邻接多重表：A-B边只存储一次，但同时链接到A和B
    
    数据成员：
    - v1, v2: 边连接的两个顶点
    - next_v1: v1的下一条边（沿着v1的边链表）
    - next_v2: v2的下一条边（沿着v2的边链表）
    - visited: 边是否已访问（用于删除、遍历等操作）
    """
    def __init__(self, v1, v2, weight=1):
        self.v1 = v1              # 顶点1
        self.v2 = v2              # 顶点2
        self.weight = weight      # 权重
        self.next_v1 = None       # v1的下一条边
        self.next_v2 = None       # v2的下一条边
        self.visited = False      # 标记是否访问过（边操作时很有用）

class VertexNodeMulti:
    """
    顶点节点（多重表）
    每个顶点只需要一个指针：指向第一条关联的边
    """
    def __init__(self, data):
        self.data = data
        self.first_edge = None  # 第一条关联的边

class AdjacencyMultiList:
    """
    邻接多重表：无向图的优化存储结构
    
    为什么需要这个结构？
    问题：传统邻接表存储无向图时，每条边存储两次
    - A-B 存储为：A的列表中有B，B的列表中有A
    - 如果要删除边，需要删除两次
    - 浪费空间，操作复杂
    
    解决方案：一条边只用一个节点，但这个节点同时链接到两个顶点
    - A-B 只创建一个边节点
    - 这个节点既在A的边链表中，也在B的边链表中
    """
    
    def __init__(self):
        self.vertices = {}
    
    def add_vertex(self, vertex):
        """添加顶点"""
        if vertex not in self.vertices:
            self.vertices[vertex] = VertexNodeMulti(vertex)
    
    def add_edge(self, v1, v2, weight=1):
        """
        添加无向边
        
        关键操作：
        1. 创建一个边节点（连接v1和v2）
        2. 将这个边节点插入v1的边链表
        3. 将同一个边节点插入v2的边链表
        
        注意：是"同一个"边节点在两个链表中！
        """
        self.add_vertex(v1)
        self.add_vertex(v2)
        
        # 创建边节点（一条边对应一个节点）
        new_edge = EdgeNodeMulti(v1, v2, weight)
        
        # 插入v1的边链表（头插法）
        new_edge.next_v1 = self.vertices[v1].first_edge
        self.vertices[v1].first_edge = new_edge
        
        # 插入v2的边链表（头插法，注意：同一个边节点）
        new_edge.next_v2 = self.vertices[v2].first_edge
        self.vertices[v2].first_edge = new_edge
    
    def get_neighbors(self, vertex):
        """
        获取所有邻居
        
        关键逻辑：遍历顶点的边链表时，需要判断：
        - 如果 edge.v1 == vertex，邻居是 edge.v2，下一条边是 edge.next_v1
        - 如果 edge.v2 == vertex，邻居是 edge.v1，下一条边是 edge.next_v2
        
        这就是"多重"的含义：同一条边，对不同顶点有不同的next指针
        """
        if vertex not in self.vertices:
            return []
        
        neighbors = []
        edge = self.vertices[vertex].first_edge
        
        while edge:
            # 找到另一个顶点（邻居）
            if edge.v1 == vertex:
                neighbors.append(edge.v2)
                edge = edge.next_v1  # 沿着v1的边链表移动
            else:
                neighbors.append(edge.v1)
                edge = edge.next_v2  # 沿着v2的边链表移动
        
        return neighbors
    
    def display(self):
        """显示图的结构"""
        print("\n邻接多重表表示：")
        for vertex in sorted(self.vertices.keys()):
            neighbors = self.get_neighbors(vertex)
            print(f"顶点 {vertex}: {neighbors}")

# 创建示例无向图
g_multi = AdjacencyMultiList()

# 添加无向边（注意：无向图每条边只添加一次）
undirected_edges = [('A', 'B'), ('A', 'D'), ('B', 'C'), 
                   ('B', 'E'), ('C', 'E'), ('D', 'E')]

for v1, v2 in undirected_edges:
    g_multi.add_edge(v1, v2)

g_multi.display()

print("\n查询示例：")
print(f"顶点 E 的邻居: {g_multi.get_neighbors('E')}")
print(f"顶点 B 的邻居: {g_multi.get_neighbors('B')}")

print("\n✅ 优点：无向图边操作简单，一条边只存一次")
print("❌ 缺点：实现复杂，只适用于无向图\n")


# ==================== 5. 边集数组实现 ====================
print("=" * 60)
print("5: 边集数组 (Edge Set Array)")
print("=" * 60)
print("特点：最简单，直接用数组存边，适合边操作算法\n")

class EdgeSetArray:
    """
    边集数组：最简单的图存储结构
    
    核心思想：就是一个边的列表，每条边记录 (起点, 终点, 权重)
    
    类比：购物清单，只记录要买什么，不管商品之间的关系
    
    为什么需要这个简单的结构？
    - 某些算法只关心边，不关心顶点之间的邻接关系
    - 例如：Kruskal 最小生成树算法
      1. 将所有边按权重排序
      2. 依次选择权重最小的边
      3. 检查是否形成环
    
    这个过程不需要快速查询"顶点的邻居"，只需要遍历所有边
    """
    
    def __init__(self):
        
        # 核心数据结构：简单的列表，存储所有边
        # 每条边是一个元组：(起点, 终点, 权重)
        self.edges = []
    
    def add_edge(self, u, v, weight=1):
        """
        添加边
        时间复杂度：O(1) - 直接在列表末尾添加
        """
        self.edges.append((u, v, weight))
    
    def sort_by_weight(self):
        """
        按权重排序（Kruskal算法的第一步）
        
        为什么要排序？
        - Kruskal算法需要按权重从小到大选择边
        - 排序后，可以顺序遍历，保证每次选到最小权重的边
        
        时间复杂度：O(E log E)
        """
        self.edges.sort(key=lambda x: x[2])
    
    def display(self):
        """显示所有边（清晰展示边的信息）"""
        print("\n边集数组：")
        print("序号  起点  终点  权重")
        print("-" * 30)
        for i, (u, v, w) in enumerate(self.edges):
            print(f"{i:>3}   {u:>4} -> {v:<4}  {w:>3}")
    
    def get_edges_count(self):
        """获取边数"""
        return len(self.edges)

# 创建示例图
g_edge = EdgeSetArray()

# 添加边（带权重，方便排序）
edges = [('A', 'B', 5), ('A', 'D', 3), ('B', 'C', 2), 
         ('B', 'E', 6), ('C', 'E', 4), ('D', 'E', 1)]

for u, v, w in edges:
    g_edge.add_edge(u, v, w)

g_edge.display()

print("\n排序后（按权重）：")
g_edge.sort_by_weight()
g_edge.display()

print("\n查询示例：")
print(f"总边数: {g_edge.get_edges_count()}")
print(f"权重最小的边: {g_edge.edges[0]}")

print("\n✅ 优点：实现简单，适合Kruskal等边操作算法")
print("❌ 缺点：查询顶点邻居效率低 O(E)\n")

print("=" * 60)
print("🎉 五种图存储结构演示完成！")
print("=" * 60)
