"""
    练习14-2: 布隆过滤器基础练习
"""

import hashlib
import math
from typing import List


class BloomFilter:
    """简化的布隆过滤器实现"""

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


def main():
    """主函数 - 演示布隆过滤器假阳性情况"""
    print("--- 布隆过滤器演示（含假阳性案例） ---")

    # 创建布隆过滤器（容量 50 位，5 个哈希函数）
    bloom = BloomFilter(size=50, hashCount=5)

    # 待插入的元素
    insertedItems = [
        'apple', 'banana', 'cherry', 'date', 'elderberry',
        'fig', 'grape', 'honeydew', 'kiwi', 'lemon',
        'mango', 'nectarine', 'orange', 'papaya', 'quince'
    ]

    # 添加元素
    for item in insertedItems:
        bloom.add(item)
    print(f"已添加 {len(insertedItems)} 个元素到布隆过滤器。")

    # 测试查询（包含已存在 + 不存在的）
    testQueries = insertedItems[:5] + [  # 前5个是实际存在的
        'raspberry', 'strawberry', 'tangerine', 'watermelon', 'yuzu',
        'pineapple', 'blueberry', 'blackberry', 'coconut', 'dragonfruit'
    ]

    falsePositives = []
    print("\n查询结果：")
    for query in testQueries:
        exists = bloom.contains(query)
        actual = query in insertedItems
        result = "存在" if exists else "不存在"
        print(f"查询 '{query}': {result} (实际: {'存在' if actual else '不存在'})")
        if exists and not actual:
            falsePositives.append(query)

    # 输出统计信息
    print("\n布隆过滤器统计信息：")
    stats = bloom.getStats()
    for k, v in stats.items():
        print(f"{k}: {v}")

    # 展示假阳性
    if falsePositives:
        print("\n检测到假阳性：")
        print(", ".join(falsePositives))
    else:
        print("\n未检测到假阳性。")


if __name__ == '__main__':
    main()
