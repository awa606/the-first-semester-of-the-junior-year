# -*- coding: utf-8 -*-
"""
Created on Mon  Aug  3 17:22:50 2025

@author: Administrator
"""

# =============================================================================
# 懒计算 + 缓存：查询时才计算目录/文件的“子树总大小”，并记忆化缓存，加速后续查询。
# 假设树是静态的（无后续修改），适合“一次构建，多次查询”的场景。
# =============================================================================


class DirNode:
    """目录/文件节点：用来构建树状文件系统结构"""
    def __init__(self, name, path):
        self.name = name              # 节点名称
        self.path = path              # 唯一完整路径
        self.children = {}            # 子节点字典：name -> DirNode
        self.size = 0                 # 文件大小（字节）；目录默认0，靠子树相加得到

    def is_file(self):
        # 约定：没有子节点就视为“文件”；有子节点视为“目录”
        return len(self.children) == 0


class LinkedCache:
    """联动缓存：路径 -> 节点（path_cache）；节点 -> 子树大小（meta_cache）"""

    def __init__(self):
        self.path_cache = {}  # str -> DirNode
        self.meta_cache = {}  # DirNode -> int（子树总大小，字节）

    def add_node(self, node):
        """把节点登记到路径缓存。路径唯一，后加入的会覆盖。"""
        self.path_cache[node.path] = node

    def clear_cache(self):
        """如果树结构/文件大小可能变化，清空元数据缓存。静态树场景可不调用。"""
        self.meta_cache.clear()

    def compute_meta(self, node):
        """
        计算并缓存节点的“子树总大小”（目录=所有子节点之和；文件=自身size）。
        命中缓存 -> O(1) 返回；未命中 -> 递归计算并写入缓存。
        """
        # 命中缓存
        if node in self.meta_cache:
            return self.meta_cache[node]

        # 未命中 -> 计算
        if node.is_file():
            total = node.size
        else:
            total = 0
            for child in node.children.values():
                total += self.compute_meta(child)

        # 写缓存
        self.meta_cache[node] = total
        return total

    def query(self, path):
        """
        链式查询：路径 -> 节点 -> 元数据（子树大小）。
        返回友好字符串；路径不存在则提示错误。
        """
        node = self.path_cache.get(path)
        if node is None:
            return f"错误：路径不存在 -> {path}"

        total = self.compute_meta(node)
        return f"路径: {path} → 大小: {total} B"


class NoCache(LinkedCache):
    """无缓存版本：每次调用都完整递归子树，用于对比 DP 优化效果。"""
    def compute_meta(self, node):
        if node.is_file():
            return node.size
        total = 0
        for child in node.children.values():
            total += self.compute_meta(child)
        return total


# ---------------------- Demo & 性能对比 ----------------------
import time


def print_tree(node, indent=0):
    """递归打印树结构（辅助可视化）"""
    print("  " * indent + f"- {node.name} ({node.path}, size={node.size})")
    for child in node.children.values():
        print_tree(child, indent + 1)


def add_all_nodes(cache, node):
    """把整棵树的节点都登记到 path_cache（避免查不到路径）"""
    cache.add_node(node)
    for child in node.children.values():
        add_all_nodes(cache, child)


if __name__ == "__main__":
    # 构建一棵稍大的树
    root = DirNode("root", "/")

    dir1 = DirNode("dir1", "/dir1")
    file1 = DirNode("file1.txt", "/dir1/file1.txt"); file1.size = 100
    file2 = DirNode("file2.txt", "/dir1/file2.txt"); file2.size = 200
    dir1.children["file1.txt"] = file1
    dir1.children["file2.txt"] = file2
    root.children["dir1"] = dir1

    dir2 = DirNode("dir2", "/dir2")
    subdir = DirNode("subdir", "/dir2/subdir")
    file3 = DirNode("file3.txt", "/dir2/subdir/file3.txt"); file3.size = 300
    subdir.children["file3.txt"] = file3
    dir2.children["subdir"] = subdir
    file4 = DirNode("file4.txt", "/dir2/file4.txt"); file4.size = 400
    dir2.children["file4.txt"] = file4
    root.children["dir2"] = dir2

    file5 = DirNode("file5.txt", "/file5.txt"); file5.size = 500
    root.children["file5.txt"] = file5

    for i in range(100):
        extra = DirNode(f"extra{i}.txt", f"/extra{i}.txt")
        extra.size = 10
        root.children[extra.name] = extra

    # 初始化两个管理器，并登记整棵树
    cache = LinkedCache(); add_all_nodes(cache, root)
    nocache = NoCache();   add_all_nodes(nocache, root)

    # 快速验证
    print("有缓存查询根大小:", cache.query("/"))
    print("无缓存查询根大小:", nocache.query("/"))

    # 多次查询的耗时对比
    num_queries = 100

    t0 = time.time()
    for _ in range(num_queries):
        cache.query("/")
    t1 = time.time()
    print(f"有缓存 {num_queries} 次查询时间: {t1 - t0:.6f} 秒")

    t0 = time.time()
    for _ in range(num_queries):
        nocache.query("/")
    t1 = time.time()
    print(f"无缓存 {num_queries} 次查询时间: {t1 - t0:.6f} 秒")
