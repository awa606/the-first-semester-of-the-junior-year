"""
    实现哈希表
"""
from typing import List, Optional, Any, Generator


class Node:
    __slots__ = ('key', 'value', 'next')

    def __init__(self, key, value):
        self.key = key
        self.value = value


class HashTable:
    def __init__(self, size=10):
        self.size = size
        self.buckets: List[Optional[Node]] = [None] * self.size

    def hashFunction(self, key) -> int:
        """ 自定义哈希函数：将键转换为字符串后计算ASCII和，然后取模 """
        keyStr = str(key)
        hashVal = 0
        PRIME = 31
        
        for char in keyStr:
            hashVal = (hashVal * PRIME + ord(char)) % self.size
        return hashVal

    def set(self, key, value):
        """ 插入键值对 """
        index = self.hashFunction(key)
        node = self.buckets[index]

        while node:
            if node.key == key:
                node.value = value
                return
            node = node.next
        
        newNode = Node(key, value)
        newNode.next = self.buckets[index]
        self.buckets[index] = newNode


    def get(self, key):
        """ 获取键对应的值 """
        index = self.hashFunction(key)
        node = self.buckets[index]

        while node is not None:
            if node.key == key:
                return node.value
            node = node.next

        return None

    def remove(self, key):
        """ 删除键值对 """
        index = self.hashFunction(key)
        node = self.buckets[index]

        while node is not None:
            if node.key == key:
                if node == self.buckets[index]:
                    self.buckets[index] = node.next
                else:
                    prev.next = node.next
                return
            prev = node
            node = node.next

         

    def contain(self, key) -> bool:
        """ 是否包含键 """
        return self.get(key) is not None

    def values(self) -> Generator[Any, None, None]:
        """ 生成所有值的生成器 """
        for block in self.blocks:
            if block is not None:
                yield block.value

    def keys(self) -> Generator[Any, None, None]:
        """ 生成所有键的生成器 """
        for block in self.blocks:
            if block is not None:
                yield block.key


# 测试示例
if __name__ == "__main__":
    ht = HashTable(10)

    # 插入数据
    ht.set("name", "Alice")
    ht.set("age", 25)
    ht.set("city", "Paris")
    ht.set("name", "Bob")  # 更新已有键

    # 查找数据
    print("name:", ht.get("name"))  # 输出: Bob
    print("city:", ht.get("city"))  # 输出: Paris

    # 删除数据
    ht.remove("age")

    # 检查键是否存在
    print("\n'name' in table:", ht.contain("name"))  # 输出: True
    print("'age' in table:", ht.contain("age"))  # 输出: False

    print(list(ht.values()))
    print(list(ht.keys()))

    # print("=== 测试冲突处理 ===")
    # # 这些键会产生哈希冲突
    # ht.set("abc", "value1")  # 哈希值: (97 + 98 + 99) % 10 = 2
    # ht.set("cba", "value2")  # 哈希值: (99 + 98 + 97) % 10 = 2
    # ht.set("bca", "value3")  # 哈希值: (98 + 99 + 97) % 10 = 2
    #
    # print("\n获取冲突键:")
    # print("abc:", ht.get("abc"))  # value1
    # print("cba:", ht.get("cba"))  # value2
    # print("bca:", ht.get("bca"))  # value3
