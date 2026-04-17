"""带权重的无向图数据结构，+深度优先搜索（DFS）和广度优先搜索（BFS）两种图遍历算法。"""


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
        self.verList[f].\
            addNeighbor(self.verList[t], weight)
        self.verList[t].\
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
        visited = []
        queue = [startKey] # 记录访问顺序
        
        while queue:
            currentKey = queue.pop(0)
            if currentKey not in visited:
                visited.append(currentKey)
                currentVertex = self.getVertex(currentKey)
                for neighbor in currentVertex.getConnections():
                    nbrKey = neighbor.getId()
                    if nbrKey not in visited and nbrKey not in queue:
                        queue.append(nbrKey)


        return visited

    def __iter__(self):
        return iter(self.verList.values())

    def __contains__(self, n):
        return n in self.verList


def main():
    # 创建图对象
    g = Graph()

    # 添加一些边（如果顶点不存在会自动创建）
    g.addEdge('A', 'B', 5)
    g.addEdge('A', 'C', 3)
    g.addEdge('B', 'C', 2)
    g.addEdge('C', 'D', 4)

    # 遍历所有顶点
    for v in g:
        print("顶点:", v.getId())
        print(v)
        for nbr in v.getConnections():
            print(f"  -> 与 {nbr.getId()} 相连，权重为 {v.getWeight(nbr)}")
    print("DFS:", g.depthFirstSearch('A'))
    print("BFS:", g.breadthFirstSearch('A'))

if __name__ == '__main__':
    main()
