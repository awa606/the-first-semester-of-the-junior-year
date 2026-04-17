# -*- coding: utf-8 -*-
"""
Created on Mon  Aug  3 17:22:50 2025

@author: Administrator
"""

# =============================================================================
# 
# 代码框架的核心是"懒计算 + 缓存"：元数据只有在查询时才计算，且结果被缓存以支持后续快速访问。
# 
# 假设树是静态的（无动态更新），适合于一次性构建后多次查询的场景。
# 
# 如果树规模很大，递归计算可能导致栈溢出，但缓存能显著减少计算开销（时间复杂度从O(N)降到O(1)后的查询）。
# =============================================================================


class DirNode:
    """添加目录/文件节点，用于构建树状文件系统结构"""
    
    # =============================================================================
    #     
    #     DirNode：这是一个树节点类，用于构建目录/文件树结构。
    #     每个节点有名称、路径、子节点字典（children，用于存储子文件/目录）和大小（size，对于文件是实际大小，对于目录是计算得到的子树总大小）。
    #     它支持树状层次结构，便于表示嵌套目录。
    # =============================================================================
    
    
    
    def __init__(self, name, path):
        self.name = name  # 节点名称（如文件名或目录名）
        self.path = path  # 完整路径（如"/file.txt"），用于唯一标识节点
        self.children = {}  # 子节点字典：键为子节点名称，值为DirNode实例（支持嵌套目录）
        self.size = 0  # 大小：对于文件是实际字节大小；对于目录初始为0，后续计算子树总大小

    def is_file(self):
        """判断节点是否为文件"""
        return len(self.children) == 0


class LinkedCache:
    
    """联动缓存管理器：路径→节点→元数据。通过缓存实现高效的链式查询和计算"""
    
    # ================================================================================================
    #        LinkedCache：这是一个缓存管理器类，负责"链式依赖"的处理：
    #        path_cache：一个字典，用于快速从路径字符串映射到对应节点，避免每次查询都从根节点遍历树。
    #        meta_cache：一个字典，用于缓存节点的计算结果（子树大小），实现记忆化（memoization），防止在树遍历中重复计算子树。
    #        add_node：添加节点到路径缓存。
    #        compute_meta：递归计算节点的大小。如果是文件，直接返回size；如果是目录，累加所有子节点的compute_meta结果。
    #        计算前检查meta_cache，如果已缓存则直接返回，否则计算后存入缓存。
    #        query：入口方法，通过路径获取节点，然后调用compute_meta获取大小，并格式化输出。如果路径不存在，返回错误消息。
    # 
    # # ==============================================================================================
            
    
    def __init__(self):
        self.path_cache = {}  # 路径→节点 的字典缓存，用于快速路径查找
        self.meta_cache = {}  # 节点→元数据（子树大小） 的字典缓存，用于记忆化避免重复计算

    def add_node(self, node):
        
        """添加节点到路径缓存。
        注意：假设路径唯一，如果路径已存在会覆盖原有节点。
        """
        self.path_cache[node.path] = node

    def compute_meta(self, node):
        
        """
        计算并缓存元数据（子树大小）。
        使用递归 + 记忆化：如果节点已在meta_cache中，直接返回缓存值；
        否则计算大小（文件用自身size，目录累加子节点），然后存入缓存。
        这避免了树遍历中的子问题重复计算，时间复杂度优化为O(树节点数)。
                
        """
        if node in self.meta_cache: # 检查缓存
            return self.meta_cache[node]
        
        if node.is_file():
            total = node.size
        else:
            total = 0
            for child in node.children.values(): # 递归累加子树大小
                total += self.compute_meta(child)
        
        self.meta_cache[node] = total
        return total
        

# =============================================================================
#   # DP优点1: 检查缓存，避免重复计算（命中率高时O(1)）,否则计算大小（文件用自身size，目录累加子节点），然后存入缓存。 
#   # DP优点2: 计算后存储，结果可复用于上层或多次查询
#    这避免了树遍历中的子问题重复计算，时间复杂度优化为O(树节点数)。 
      # DP整体优点: 摊销效率，从指数级降到线性#    
# =============================================================================
        
                
               # DP检查点：命中缓存
             # 命中缓存，直接返回
        
        # 计算大小（文件直接用自身大小，目录累加子节点）
          # 文件节点（无子节点）
           
              # 目录节点
             # 递归累加子树大小
        
         # DP存储点：缓存结果
        

    def query(self, path):
        
        """链式查询：路径→节点→元数据。
        步骤：1. 从路径缓存获取节点；2. 计算/获取元数据；3. 格式化输出。
        如果路径不存在，返回错误消息。
        """
        # 1. 路径缓存获取节点
        node = self.path_cache.get(path)
        if not node:
            return "Error: Path not found."

        # 2. 节点获取元数据（自动触发计算如果未缓存）
        total = self.compute_meta(node)
        return f"Path: {path}, Size: {total}"


class NoCache(LinkedCache):
    
    """无缓存版本的管理器：继承LinkedCache，但compute_meta不使用meta_cache，实现纯递归计算"""
    def compute_meta(self, node):
        """纯递归计算子树大小，无缓存机制。
        每次调用都完整遍历子树，用于比较 DP优化的效果。
        """
        
        # 无缓存检查，直接计算
        if not node.children:  # 文件节点
            size = node.size
        else:  # 目录节点
            size = sum(self.compute_meta(child) for child in node.children.values())  # 递归累加
        
        return size  # 不存缓存

# 使用示例
import time


def print_tree(node, indent=0):
    """递归打印树结构，便于观察"""
    print("  " * indent + f"- {node.name} ({node.path}, size={node.size})")
    for child in node.children.values():
        print_tree(child, indent + 1)
        

if __name__ == "__main__":
    
        
    # 创建节点：构建一个简单的树结构（根目录下有一个文件）
# =============================================================================
#     root = DirNode("root", "/")
#     file = DirNode("file.txt", "/file.txt")
#     file.size = 1024  # 设置文件大小（模拟实际文件字节）
#     root.children["file.txt"] = file  # 将文件添加到根目录的子节点
# 
#     # 初始化联动缓存
#     cache = LinkedCache()
#     cache.add_node(root)  # 添加根节点到路径缓存
#     cache.add_node(file)  # 添加文件节点到路径缓存
# 
#     # 查询（自动触发元数据计算与缓存）
#     print(cache.query("/file.txt"))  # 输出: 路径: /file.txt → 大小: 1024
#     print(cache.query("/"))  # 输出: 路径: / → 大小: 1024（根目录大小等于子文件大小总和）
#     
# =============================================================================
                   
    # 构建复杂的树结构
    root = DirNode("root", "/")
    
    # 添加 dir1 和其子文件
    dir1 = DirNode("dir1", "/dir1")
    file1 = DirNode("file1.txt", "/dir1/file1.txt")
    file1.size = 100
    file2 = DirNode("file2.txt", "/dir1/file2.txt")
    file2.size = 200
    dir1.children["file1.txt"] = file1
    dir1.children["file2.txt"] = file2
    root.children["dir1"] = dir1
    
    # 添加 dir2 和其子目录 subdir 及文件
    dir2 = DirNode("dir2", "/dir2")
    subdir = DirNode("subdir", "/dir2/subdir")
    file3 = DirNode("file3.txt", "/dir2/subdir/file3.txt")
    file3.size = 300
    subdir.children["file3.txt"] = file3
    dir2.children["subdir"] = subdir
    file4 = DirNode("file4.txt", "/dir2/file4.txt")
    file4.size = 400
    dir2.children["file4.txt"] = file4
    root.children["dir2"] = dir2
    
    # 添加根下直接文件
    file5 = DirNode("file5.txt", "/file5.txt")
    file5.size = 500
    root.children["file5.txt"] = file5
    
    # 添加更多文件来使树更大，以突出优化差异（例如添加100个文件到根）
    for i in range(100):
        file = DirNode(f"extra{i}.txt", f"/extra{i}.txt")
        file.size = 10
        root.children[f"extra{i}.txt"] = file
    
    
    # 打印构建好的树结构（新增一行）
    # print_tree(root)
    
    
    # 初始化有缓存的管理器
    cache = LinkedCache()
    # 添加所有节点（需要递归添加所有子节点）
    def add_all_nodes(cache, node):
        cache.add_node(node)
        for child in node.children.values():
            add_all_nodes(cache, child)
    add_all_nodes(cache, root)
    
    # 初始化无缓存的管理器
    nocache = NoCache()
    add_all_nodes(nocache, root)
    
    # 查询一次以验证
    print("有缓存查询根大小:", cache.query("/"))
    print("无缓存查询根大小:", nocache.query("/"))
    
    # 进行DP优化比较：多次查询时间
    num_queries = 100
    
    # 有缓存
    start = time.time()
    for _ in range(num_queries):
        cache.query("/")
    end = time.time()
    print(f"有缓存 {num_queries} 次查询时间: {end - start} 秒")
    
    # 无缓存
    start = time.time()
    for _ in range(num_queries):
        nocache.query("/")
    end = time.time()
    print(f"无缓存 {num_queries} 次查询时间: {end - start} 秒")