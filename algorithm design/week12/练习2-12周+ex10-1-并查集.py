"""并查集"""


class UnionFind:
    def __init__(self, elements):
        self.parent = {e: e for e in elements}

    def find(self, x):
        # 路径压缩
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]

    def union(self, x, y):
        fx, fy = self.find(x), self.find(y)
        if fx != fy:
            self.parent[fx] = fy

    def getComponents(self):
        # 聚合所有连通分量
        groups = {}
        for node in self.parent:
            root = self.find(node)
            if root not in groups:
                groups[root] = []
            groups[root].append(node)
        return list(groups.values())


class Vertex:
    def __init__(self, key):
        self.id = key
        self.connectedTo = {}  # key:Vertex value:weight

    def addNeighbor(self, nbr, weight=0):
        self.connectedTo[nbr] = weight

    def getConnections(self):
        return self.connectedTo.keys()

    def getId(self):
        return self.id

    def getWeight(self, nbr):
        return self.connectedTo[nbr]

    def __str__(self):
        return f"{self.id} connectedTo: {[v.id for v in self.connectedTo.keys()]}"


class Graph:
    def __init__(self):
        self.verList = {}
        self.numVertices = 0

    def addVertex(self, key):
        self.numVertices = self.numVertices + 1
        newVertex = Vertex(key)
        self.verList[key] = newVertex
        return newVertex

    def getVertex(self, n):
        if n in self.verList:
            return self.verList[n]
        else:
            return None

    def addEdge(self, f, t, weight=0):
        if f not in self.verList:
            self.addVertex(f)
        if t not in self.verList:
            self.addVertex(t)
        self.verList[f]. \
            addNeighbor(self.verList[t], weight)
        self.verList[t]. \
            addNeighbor(self.verList[f], weight)

    def getVertices(self):
        return self.verList.keys()

    def depthFirstSearch(self, startKey, visited=None):
        # DFS深度优先遍历
        if visited is None:
            # 保留遍历顺序建议用list, 高效判断建议用set
            visited = list()
        visited.append(startKey)

        startVertex = self.getVertex(startKey)
        for neighbor in startVertex.getConnections():
            nbrKey = neighbor.getId()
            if nbrKey not in visited:
                self.depthFirstSearch(nbrKey, visited)
        return visited

    def breadthFirstSearch(self, startKey):
        # BFS广度优先遍历
        visited = []  # 记录访问顺序
        queue = [startKey]  # 使用 list 模拟队列

        while queue:
            currentKey = queue.pop(0)  # 出队（先进先出）
            if currentKey not in visited:
                visited.append(currentKey)
                currentVertex = self.getVertex(currentKey)
                for neighbor in currentVertex.getConnections():
                    nbrKey = neighbor.getId()
                    if nbrKey not in visited and nbrKey not in queue:
                        queue.append(nbrKey)  # 入队

        return visited

    def dijkstra(self, startKey):
        # dijkstra算法初始化
        distance = {v: float('inf') for v in self.verList}  # 距离
        previous = {v: None for v in self.verList}  # 前驱节点
        visited = set()  # 已访问节点
        distance[startKey] = 0  # 起点距离为0

        while len(visited) < len(self.verList):
            # 找到未访问中距离最小的节点
            currentKey = None
            minDist = float('inf')
            for v in self.verList:
                if v not in visited and distance[v] < minDist:
                    minDist = distance[v]
                    currentKey = v

            if currentKey is None:
                break  # 剩下的都是不可达点

            visited.add(currentKey)
            currentVertex = self.getVertex(currentKey)

            for neighbor in currentVertex.getConnections():
                nbrKey = neighbor.getId()
                if nbrKey in visited:
                    continue
                newDist = distance[currentKey] + currentVertex.getWeight(neighbor)
                if newDist < distance[nbrKey]:
                    distance[nbrKey] = newDist
                    previous[nbrKey] = currentKey

        return distance, previous

    def find(self, parent, i):
        """
            并查集中的查找操作，返回节点 i 所属集合的代表元素（根节点）。
            使用路径压缩优化，避免形成链式结构，提高效率。
        """
        if parent[i] != i:
            parent[i] = self.find(parent, parent[i])  # 路径压缩
        return parent[i]

    def union(self, parent, rank, x, y):
        """
            并查集中的合并操作，将两个集合合并。
            使用按秩合并策略，保证较小深度的树合并到较大的树上，减少树高。
        """
        xRoot = self.find(parent, x)
        yRoot = self.find(parent, y)
        if xRoot == yRoot:
            return
        if rank[xRoot] < rank[yRoot]:
            parent[xRoot] = yRoot
        elif rank[xRoot] > rank[yRoot]:
            parent[yRoot] = xRoot
        else:
            parent[yRoot] = xRoot
            rank[xRoot] += 1

    def kruskalMST(self):
        # 构建所有边（避免重复边）
        edges = []
        seen = set()
        for u in self.verList.values():
            for v in u.getConnections():
                uid, vid = u.getId(), v.getId()
                if (vid, uid) not in seen:
                    edges.append((u.getWeight(v), uid, vid))
                    seen.add((uid, vid))

        edges.sort()  # 按权重升序

        parent = {v: v for v in self.verList}
        rank = {v: 0 for v in self.verList}

        mst = Graph()  # 新建最小生成树图

        for weight, u, v in edges:
            if self.find(parent, u) != self.find(parent, v):
                self.union(parent, rank, u, v)
                mst.addEdge(u, v, weight)

        return mst

    def __iter__(self):
        return iter(self.verList.values())

    def __contains__(self, n):
        return n in self.verList

    def __str__(self):
        result = "图结构如下：\n"
        for v in self.verList.values():
            connections = ", ".join(
                f"{nbr.getId()}({v.getWeight(nbr)})"
                for nbr in v.getConnections()
            )
            result += f"{v.getId()} --> {connections}\n"
        return result


def main():
    # 创建图对象
    g = Graph()

    # 添加一些边（如果顶点不存在会自动创建）
    g.addEdge('A', 'B', 5)
    g.addEdge('A', 'C', 3)
    g.addEdge('B', 'C', 2)
    g.addEdge('C', 'D', 4)
    g.addEdge('F', 'E', 1)

    print("\n====== 使用并查集判断节点是否连通 ======")
    pass

    # 测试任意两点是否连通
    testPairs = [('A', 'D'), ('A', 'B'),
                 ('A', 'F'), ('E', 'F'), ('E', 'A')]

    pass



if __name__ == '__main__':
    main()
