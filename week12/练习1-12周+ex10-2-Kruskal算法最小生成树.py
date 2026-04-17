"""Kruskal算法最小生成树"""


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

    def kruskalMST(self):
        # Kruskal最小生成树算法
        vertices = list(self.verList.values())
        uf = UnionFind(vertices)
        edges = []
        for u_key ,u_vertex in self.verList.items():
            for v_key, v_vertex in self.verList.items():
                v_key = v_vertex.getId()
                if u_key < v_key:
                    w = u_vertex.getWeight(v_vertex)
                    edges.append((w, u_key, v_key))
        
        edges.sort(key=lambda x: x[0])
        mst =Graph()
        for v in vertices:
            mst.addVertex(v)
        for w , u , v in edges:
            if uf.find(u) != uf.find(v):
                uf.union(u, v)
                mst.addEdge(u, v, w)
        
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


def compareWithMST(oldGraph, mstGraph):
    print("=== 原始图结构 ===")
    print(oldGraph)
    print("=== 最小生成树结构 ===")
    print(mstGraph)

    # 边集合统一格式为 (min, max)
    def collectEdges(graph):
        edgeSet = set()
        for currentVertex in graph.verList.values():
            for connectionVertex in currentVertex.getConnections():
                edge = tuple(sorted((currentVertex.getId(), connectionVertex.getId())))
                edgeSet.add(edge)
        return edgeSet

    originalEdges = collectEdges(oldGraph)
    mstEdges = collectEdges(mstGraph)

    removedEdges = originalEdges - mstEdges

    print("=== 被省略的边 ===")
    for u, v in removedEdges:
        weight = oldGraph.verList[u].getWeight(oldGraph.verList[v])
        print(f"{u} -- {v}  权重: {weight}")


def main():
    # 创建图对象
    g = Graph()

    # 添加一些边（如果顶点不存在会自动创建）
    g.addEdge('A', 'B', 5)
    g.addEdge('A', 'C', 3)
    g.addEdge('B', 'C', 2)
    g.addEdge('C', 'D', 4)

    print("====== 最小生成树（Kruskal） ======")
    mstGraph = g.kruskalMST()
    compareWithMST(g, mstGraph)


if __name__ == '__main__':
    main()
