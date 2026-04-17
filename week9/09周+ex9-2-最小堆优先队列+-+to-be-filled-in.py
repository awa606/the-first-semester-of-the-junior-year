"""堆优先队列"""


class MinHeap:
    """ 最小堆优先队列 """

    def __init__(self):
        self.heap = []

    def push(self, item):
        self.heap.append(item)
        self.__shiftUp(len(self.heap) - 1)

    def pop(self):
        if not self.heap:
            return None
        self.__swap(0, len(self.heap) - 1)
        min_item = self.heap.pop()
        self.__shiftDown(0)
        return min_item

    def __shiftUp(self, idx):
        

    def __shiftDown(self, idx):


    def __swap(self, i, j):
        self.heap[i], self.heap[j] = self.heap[j], self.heap[i]

    def isEmpty(self):
        return len(self.heap) == 0
