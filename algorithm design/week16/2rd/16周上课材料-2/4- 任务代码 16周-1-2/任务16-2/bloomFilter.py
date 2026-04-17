"""
    布隆过滤器实现模块
"""

import hashlib
import math
from typing import List


class BloomFilter:
    """ 布隆过滤器 """

    def __init__(self, size, hashCount):
        self.size = size
        self.hashCount = hashCount
        self.bitArray = [False] * size
        self.elementCount = 0

    def __hashFunctions(self, item: str) -> List[int]:
        """生成多个哈希值"""
        hashes = []
        for i in range(self.hashCount):
            hashObj = hashlib.md5()
            hashObj.update(f"{item}_{i}".encode('utf-8'))
            hashValue = int(hashObj.hexdigest(), 16)
            hashes.append(hashValue % self.size)
        return hashes

    def add(self, item: str):
        """添加元素到布隆过滤器"""
        hashValues = self.__hashFunctions(item)
        for hashValue in hashValues:
            self.bitArray[hashValue] = True
        self.elementCount += 1

    def contains(self, item: str) -> bool:
        """检查元素是否可能在布隆过滤器中"""
        hashValues = self.__hashFunctions(item)
        for hashValue in hashValues:
            if not self.bitArray[hashValue]:
                return False
        return True

    def getStats(self):
        """获取统计信息"""
        return {
            'size': self.size,
            'hashCount': self.hashCount,
            'elementCount': self.elementCount,
            'falsePositiveRate': self.__estimateFalsePositiveRate()
        }

    def __estimateFalsePositiveRate(self) -> float:
        """估算误判率"""
        if self.elementCount == 0:
            return 0.0
        return (1 - math.exp(-self.hashCount * self.elementCount / self.size)) ** self.hashCount
