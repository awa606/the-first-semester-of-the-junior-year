"""Dijkstra算法"""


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
        distance = {v : float('inf') for v in self.verList}
        previous = {v : None for v in self.verList}
        visited = set() 
        distance[startKey] = 0

        while len(visited) < len(self.verList):  
            minDist = None 
            currentKey = float('inf') 
            for v in self.verList:  
                if v not in visited and distance[v] < minDist:
                    currentKey = v
        
            if currentKey is None:  
                break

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

    print(g.dijkstra("A"))


if __name__ == '__main__':
    main()
