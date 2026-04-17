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
        fx,fy = self.find(x), self.find(y)
        if fx != fy:
            self.parent[fx] = fy

    def getComponents(self):
        # 聚合所有连通分量
        groups = {}
        for node in self.parent:
            root = self.find(node)
            groups.setdefault(root, []).append(node)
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
    uf = UnionFind(g.getVertices())

    for v in g.verList.values():
        for nbr in v.getConnections():
            uf.union(v.getId(), nbr.getId())
            print(uf.find(v.getId()), uf.find(nbr.getId()))
            print(v.getId(),nbr.getId())
            print(uf.parent)

    # 测试任意两点是否连通
    testPairs = [('A', 'D'), ('A', 'B'),
                 ('A', 'F'), ('E', 'F'), ('E', 'A')]

    for u, v in testPairs:

        if uf.find(u) == uf.find(v):
            print(u,v)
            print(uf.find(u) ,uf.find(v) )
            print(f"{u} 与 {v} 是连通的√")
        else:
            print(u,v)
            print(uf.find(u), uf.find(v))
            print(f"{u} 与 {v} 不连通×")



if __name__ == '__main__':
    main()
