"""
    哈希表优化
"""
from typing import List, Optional, Any, Generator, Tuple


class Node:
    __slots__ = ('key', 'value', 'next')

    def __init__(self, key: Any, value: Any):
        self.key = key
        self.value = value
        self.next: Optional[Node] = None  # 关键修复：添加next指针


class HashTable:
    def __init__(self, size: int = 10):
        self.size = size
        self.buckets: List[Optional[Node]] = [None] * self.size

    def hashFunction(self, key: Any) -> int:
        """ 改进的哈希函数：使用多项式累积减少冲突 """
        pass

    def set(self, key: Any, value: Any) -> None:
        """ 插入/更新键值对，处理哈希冲突 """
        pass

    def get(self, key: Any) -> Any:
        """获取键对应的值，支持链表遍历"""
        pass

    def remove(self, key: Any) -> None:
        """ 删除键值对，处理链表节点删除 """
        index = self.hashFunction(key)
        node = self.buckets[index]
        prev = None

        while node:
            if node.key == key:
                if prev:
                    prev.next = node.next  # 中间节点删除
                else:
                    self.buckets[index] = node.next  # 头节点删除
                return
            prev = node
            node = node.next

        raise KeyError(f"Key '{key}' not found")

    def contain(self, key: Any) -> bool:
        """ 检查键是否存在 """
        try:
            self.get(key)
            return True
        except KeyError:
            return False

    def keys(self) -> Generator[Any, None, None]:
        """ 生成所有键的生成器（高效遍历） """
        for bucket in self.buckets:
            node = bucket
            while node:
                yield node.key
                node = node.next

    def values(self) -> Generator[Any, None, None]:
        """ 生成所有值的生成器 """
        for bucket in self.buckets:
            node = bucket
            while node:
                yield node.value
                node = node.next

    def items(self) -> Generator[Tuple[Any, Any], None, None]:
        """ 生成所有键值对的生成器 """
        for bucket in self.buckets:
            node = bucket
            while node:
                yield node.key, node.value
                node = node.next


# 测试验证
if __name__ == "__main__":
    ht = HashTable(5)  # 使用小尺寸测试冲突处理

    print("=== 测试冲突处理 ===")
    # 这些键会产生哈希冲突
    ht.set("abc", "value1")  # 哈希值: (97*31^2 + 98*31 + 99) % 5 = 2
    ht.set("cba", "value2")  # 哈希值: (99*31^2 + 98*31 + 97) % 5 = 2
    ht.set("bca", "value3")  # 哈希值: (98*31^2 + 99*31 + 97) % 5 = 2

    print("\n获取冲突键:")
    print("abc:", ht.get("abc"))  # value1
    print("cba:", ht.get("cba"))  # value2
    print("bca:", ht.get("bca"))  # value3

    print("\n=== 测试更新 ===")
    ht.set("abc", "updated value")
    print("abc更新后:", ht.get("abc"))  # updated_value

    # 删除
    ht.remove("cba")

    print("\n=== 测试存在性 ===")
    print("abc存在:", ht.contain("abc"))  # True
    print("cba存在:", ht.contain("cba"))  # False

    print(list(ht.keys()))
    print(list(ht.values()))
    print(list(ht.items()))
