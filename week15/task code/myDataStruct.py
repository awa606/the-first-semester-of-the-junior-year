import math
from typing import List, Optional, Any, Generator, Union, Tuple


class Node:
    __slots__ = ('key', 'value', 'next')

    def __init__(self, key: Any, value: Any):
        self.key = key
        self.value = value
        self.next: Optional['Node'] = None


class HashTable:
    DEFAULT_SIZE = 16
    LOAD_FACTOR_THRESHOLD = 0.75  # 负载因子阈值

    def __init__(self, size: int = DEFAULT_SIZE):
        self.size = self._next_power_of_two(size)  # 确保大小为2的幂
        self.count = 0  # 添加元素计数
        self.buckets: List[Optional[Node]] = [None] * self.size

    @staticmethod
    def _next_power_of_two(n: int) -> int:
        """返回大于等于n的最小的2的幂"""
        return 1 if n == 0 else 2 ** math.ceil(math.log2(n))

    def _resize(self, new_size: int) -> None:
        """调整哈希表大小并重新哈希所有元素"""
        old_buckets = self.buckets
        self.size = new_size
        self.buckets = [None] * self.size
        self.count = 0  # 重置计数，将在重新插入时增加

        # 重新插入所有元素
        for bucket in old_buckets:
            node = bucket
            while node:
                # 使用set方法重新插入，会自动更新计数
                self.set(node.key, node.value)
                node = node.next

    def _check_resize(self) -> None:
        """检查是否需要调整大小"""
        load_factor = self.count / self.size
        if load_factor >= self.LOAD_FACTOR_THRESHOLD:
            self._resize(self.size * 2)

    def hashFunction(self, key: Any) -> int:
        """改进的哈希函数：使用多项式累积减少冲突"""
        keyStr = str(key)
        hashVal = 0
        PRIME = 31  # 使用质数减少碰撞

        for char in keyStr:
            # 多项式累积：hash = (hash * PRIME + char_code) % size
            hashVal = (hashVal * PRIME + ord(char)) % self.size
        return hashVal

    def set(self, key: Any, value: Any) -> None:
        """插入/更新键值对，处理哈希冲突"""
        # 检查是否需要调整大小
        self._check_resize()

        index = self.hashFunction(key)
        node = self.buckets[index]

        # 遍历链表查找是否已存在
        while node:
            if node.key == key:
                node.value = value  # 更新已有键的值
                return
            node = node.next

        # 创建新节点并添加到链表头部
        newNode = Node(key, value)
        newNode.next = self.buckets[index]
        self.buckets[index] = newNode
        self.count += 1  # 增加元素计数

    def get(self, key: Any, default: Optional[Any] = None) -> Any:
        """
        获取键对应的值，支持默认值返回
        :param key: 要查找的键
        :param default: 当键不存在时返回的默认值（可选）
        :return: 键对应的值或默认值
        """
        index = self.hashFunction(key)
        node = self.buckets[index]

        # 遍历链表查找键
        while node:
            if node.key == key:
                return node.value
            node = node.next

        # 未找到键的处理
        if default is not None:
            return default
        raise KeyError(f"Key '{key}' not found")

    def setdefault(self, key: Any, default: Any = None) -> Any:
        """
        如果键存在则返回其值，如果不存在则插入键值对并返回默认值
        :param key: 要查找的键
        :param default: 键不存在时设置的默认值
        :return: 键对应的值或默认值
        """
        index = self.hashFunction(key)
        node = self.buckets[index]

        # 遍历链表查找键
        while node:
            if node.key == key:
                return node.value
            node = node.next

        # 键不存在，插入新节点
        self.set(key, default)
        return default

    def pop(self, key: Any, default: Any = None) -> Any:
        """
        删除指定键并返回其值，如果键不存在则返回默认值或引发KeyError
        :param key: 要删除的键
        :param default: 键不存在时返回的默认值（可选）
        :return: 被删除键的值
        """
        index = self.hashFunction(key)
        node = self.buckets[index]
        prev = None

        while node:
            if node.key == key:
                if prev:
                    prev.next = node.next  # 中间节点删除
                else:
                    self.buckets[index] = node.next  # 头节点删除
                self.count -= 1  # 减少元素计数
                return node.value
            prev = node
            node = node.next

        # 键不存在
        if default is not None:
            return default
        raise KeyError(f"Key '{key}' not found")

    def update(self, otherHashTabel: Union['HashTable', dict]) -> None:
        """
        用另一个哈希表或字典更新当前哈希表
        :param otherHashTabel: 另一个哈希表或字典
        """
        if isinstance(otherHashTabel, HashTable):
            for key, value in otherHashTabel.items():
                self.set(key, value)
        elif isinstance(otherHashTabel, dict):
            for key, value in otherHashTabel.items():
                self.set(key, value)
        else:
            raise TypeError("update() expects a HashTable or dict")

    def remove(self, key: Any) -> None:
        """删除键值对，处理链表节点删除（已废弃，使用pop代替）"""
        self.pop(key)  # 为了向后兼容

    def __len__(self) -> int:
        """返回哈希表中的元素数量"""
        return self.count

    def __contains__(self, key: Any) -> bool:
        """检查键是否存在"""
        try:
            self.get(key)
            return True
        except KeyError:
            return False

    def __getitem__(self, key: Any) -> Any:
        """支持类似字典的访问方式: value = table[key]"""
        return self.get(key)

    def __setitem__(self, key: Any, value: Any) -> None:
        """支持类似字典的赋值方式: table[key] = value"""
        self.set(key, value)

    def __delitem__(self, key: Any) -> None:
        """支持类似字典的删除方式: del table[key]"""
        self.pop(key)

    def clear(self) -> None:
        """清空哈希表"""
        self.buckets = [None] * self.size
        self.count = 0

    def copy(self) -> 'HashTable':
        """创建哈希表的浅拷贝"""
        newTable = HashTable(self.size)
        for key, value in self.items():
            newTable.set(key, value)
        return newTable

    def load_factor(self) -> float:
        """计算当前负载因子"""
        return self.count / self.size

    def contain(self, key: Any) -> bool:
        """检查键是否存在（兼容旧方法）"""
        return key in self

    def keys(self) -> Generator[Any, None, None]:
        """生成所有键的生成器"""
        for bucket in self.buckets:
            node = bucket
            while node:
                yield node.key
                node = node.next

    def values(self) -> Generator[Any, None, None]:
        """生成所有值的生成器"""
        for bucket in self.buckets:
            node = bucket
            while node:
                yield node.value
                node = node.next

    def items(self) -> Generator[Tuple[Any, Any], None, None]:
        """生成所有键值对的生成器"""
        for bucket in self.buckets:
            node = bucket
            while node:
                yield node.key, node.value
                node = node.next

    def __str__(self) -> str:
        """可视化哈希表内容"""
        items = []
        for key, value in self.items():
            items.append(f"{key}: {value}")
        return "{" + ", ".join(items) + "}"

    def __repr__(self) -> str:
        return f"HashTable(size={self.size}, count={self.count})"


# 测试增强的哈希表
if __name__ == "__main__":
    # 1. 测试动态扩容
    print("=== 测试动态扩容 ===")
    ht = HashTable(4)  # 初始大小为4
    print(f"初始大小: {ht.size}, 元素数: {ht.count}")

    # 添加元素直到触发扩容
    for i in range(10):
        ht.set(f"key{i}", f"value{i}")
        print(f"添加后: 大小={ht.size}, 元素数={ht.count}, 负载因子={ht.load_factor():.2f}")

    # 2. 测试新方法
    print("\n=== 测试新方法 ===")
    print("使用setdefault:", ht.setdefault("new_key", "default_value"))
    print("使用pop:", ht.pop("key0"))
    print("使用__len__:", len(ht))
    print("使用__contains__:", "key1" in ht)

    # 3. 测试字典式访问
    print("\n=== 测试字典式访问 ===")
    ht["dict_key"] = "dict_value"
    print("获取:", ht["dict_key"])
    del ht["dict_key"]
    print("删除后:", "dict_key" in ht)

    # 4. 测试更新和复制
    print("\n=== 测试更新和复制 ===")
    other = {"a": 1, "b": 2}
    ht.update(other)
    print("更新后:", ht["a"], ht["b"])

    copyHt = ht.copy()
    print("复制后:", copyHt["a"])
    copyHt["a"] = 100
    print("修改拷贝不影响原表:", ht["a"], copyHt["a"])

    # 5. 测试清空
    print("\n=== 测试清空 ===")
    ht.clear()
    print("清空后大小:", ht.size, "元素数:", len(ht))
