# -*- coding: utf-8 -*-
"""
Created on Thu Nov  6 17:39:07 2025

@author: Administrator
"""
# =============================================================================
# 
# ┌─────────────────────────────────────────────────────────────┐
# │                    应用层 (Main Program)                      │
# │  - 参数配置管理                                               │
# │  - 测试流程编排                                               │
# │  - 结果展示与分析                                             │
# └────────────────────┬────────────────────────────────────────┘
#                      │
# ┌────────────────────┴────────────────────────────────────────┐
# │                  业务逻辑层 (Business Logic)                  │
# │  ┌─────────────────┐  ┌──────────────────┐  ┌─────────────┐ │
# │  │ 树生成器         │  │  性能测试器       │  │ 可视化器     │ │
# │  │ TreeBuilder     │  │ test_cache_effect│  │ print_tree  │ │
# │  │ - 递归构建       │  │ - 基准测试        │  │ - 递归打印   │ │
# │  │ - 配额控制       │  │ - 缓存测试        │  │ - 树状格式   │ │
# │  │ - 深度验证       │  │ - 准确性验证      │  │             │ │
# │  └─────────────────┘  └──────────────────┘  └─────────────┘ │
# └────────────────────┬────────────────────────────────────────┘
#                      │
# ┌────────────────────┴────────────────────────────────────────┐
# │              核心数据层 (Core Data Layer)                     │
# │  ┌──────────────────────────────────────────────────────┐   │
# │  │         LinkedCacheSystem (联动缓存系统)               │   │
# │  │  ┌───────────────┐     ┌───────────────────────┐    │   │
# │  │  │ 路径缓存层     │     │  元数据缓存层 (DP核心)  │    │   │
# │  │  │ path_cache    │ --> │  meta_cache            │    │   │
# │  │  │ (路径→节点)    │     │  (节点→元数据)          │    │   │
# │  │  │ 解决路径解析   │     │  递归+记忆化(Memoization)│   │   │
# │  │  └───────────────┘     └───────────────────────┘    │   │
# │  │                                                        │   │
# │  │  核心方法：                                             │   │
# │  │  - _resolve_path()    路径解析算法                     │   │
# │  │  - _compute_meta()    动态规划算法 ⭐                  │   │
# │  │  - query()            查询接口                         │   │
# │  │  - invalidate()       缓存失效机制                     │   │
# │  └──────────────────────────────────────────────────────┘   │
# │                              │                               │
# │  ┌───────────────────────────┴──────────────────────────┐   │
# │  │              DirNode (目录节点)                        │   │
# │  │  - 树形数据结构                                         │   │
# │  │  - 双向链接 (parent-children)                          │   │
# │  │  - 文件/目录属性管理                                    │   │
# │  └────────────────────────────────────────────────────────┘  │
# └─────────────────────────────────────────────────────────────┘
# 
# =============================================================================
# =============================================================================
# 

# 核心设计模式
# 
# 策略模式：路径缓存 + 元数据缓存双层策略
# 
# 构建器模式：TreeBuilder封装复杂构建逻辑
# 
# 记忆化搜索：动态规划的Top-Down实现（元数据计算）
# 
# 观察者模式：缓存失效时级联更新
# 
# 
# =============================================================================

"""
联动缓存系统 - 基于动态规划的目录树缓存优化实现

核心技术：
    1. 动态规划 (Dynamic Programming) - 记忆化递归 (Memoization)
    2. 双层缓存架构 (路径缓存 + 元数据缓存)
    3. 树形数据结构 (Tree Structure)
    4. 缓存失效机制 (Cache Invalidation)

"""

import time
import random
import copy

# ======================================
# 核心数据结构：目录节点和联动缓存系统
# ======================================

class DirNode:
    """
    目录/文件节点类（树形结构的基本单元）
    
    设计模式：组合模式 (Composite Pattern)
    - 统一处理文件和目录节点
    - 递归结构支持任意深度
    
    属性说明：
        name: str - 节点名称（例如："file_1_0.txt"）
        path: str - 完整路径（例如："/dir_0_0/file_1_0.txt"）
        is_file: bool - 节点类型标识（True=文件, False=目录）
        children: dict - 子节点字典 {名称: 节点对象}
        size: int - 文件大小（字节，仅文件有效，目录为0）
        parent: DirNode - 父节点引用（用于双向遍历）
    
    时间复杂度：
        - add_child(): O(1)
        - 查找子节点: O(1) (基于字典)
    """
    def __init__(self, name, path, is_file=False):
        self.name = name
        self.path = path
        self.is_file = is_file
        self.children = {}  # 使用字典而非列表，支持 O(1)查找
        self.size = 0
        self.parent = None

    def add_child(self, child):
        """
        添加子节点并建立双向关联
        
        参数：
            child: DirNode - 要添加的子节点
        
        副作用：
            - 将child添加到当前节点的children字典
            - 设置child的parent指向当前节点
        """
        self.children[child.name] = child
        child.parent = self


class LinkedCacheSystem:
    """
    联动缓存系统（核心类，实现动态规划优化）
    
    *** 动态规划实现原理 ***：
        本系统采用"记忆化递归"(Memoization)技术，属于动态规划的Top-Down方法。
        通过缓存子问题的计算结果，避免重复计算，将指数级时间复杂度优化为线性。
    
    设计思想：
        1. 路径缓存 (path_cache): 
           - 缓存路径字符串到节点对象的映射
           - 避免重复的路径解析（字符串分割 + 树遍历）
           - 时间复杂度: O(d) → O(1)，d为路径深度
        
        2. 元数据缓存 (meta_cache): ⭐ 动态规划核心
           - 缓存节点对象到元数据的映射
           - 避免重复的递归计算（树的后序遍历）
           - 时间复杂度: O(n) → O(1)，n为子树节点数
           - 实现方式: 记忆化递归 (Memoization)
        
        3. 联动失效 (invalidate):
           - 树结构变化时同步清理缓存
           - 保证数据一致性
    
    数学模型：
        设 T(n) 为计算n个节点的目录树大小的时间复杂度
        
        无缓存情况：
            T(n) = T(n1) + T(n2) + ... + T(nk) + O(1)
            最坏情况: T(n) = O(n * h)，h为树高
        
        有缓存情况（动态规划）：
            每个节点最多计算一次
            T(n) = O(n)
        
        优化比例 = (n * h) / n = h
        对于深度为h的树，性能提升约h倍
    
    属性：
        root: DirNode - 根节点对象
        path_cache: dict - 路径缓存字典 {路径字符串: 节点对象}
        meta_cache: dict - 元数据缓存字典 {节点对象: 元数据字典}
    """
    def __init__(self, root):
        """
        初始化缓存系统
        
        参数：
            root: DirNode - 根节点对象
        
        初始状态：
            - 路径缓存预存根节点 (避免特殊处理)
            - 元数据缓存为空 (延迟计算)
        """
        self.root = root
        self.path_cache = {root.path: root}  # 预缓存根节点
        self.meta_cache = {}  # 空缓存，按需填充

    def _resolve_path(self, path):
        """
        路径解析算法：将路径字符串转换为节点对象
        
        算法流程：
            1. 特殊处理根路径 "/"
            2. 按 "/" 分割路径
            3. 从根节点开始逐级查找子节点
            4. 返回目标节点或None
        
        参数：
            path: str - 路径字符串（例如："/dir_0/file_1.txt"）
        
        返回值：
            DirNode - 路径对应的节点对象
            None - 路径不存在
        
        时间复杂度：O(d)，d为路径深度
        空间复杂度：O(d)，split()产生的列表
        
        示例：
            path = "/dir_0/file_1.txt"
            split('/') = ['', 'dir_0', 'file_1.txt']
            [1:] = ['dir_0', 'file_1.txt']
            
            遍历过程：
            root → children['dir_0'] → children['file_1.txt']
        """
        if path == '/':
            return self.root  # 快速返回根节点
        
        current = self.root
        # 分割路径并跳过首个空字符串
        for part in path.split('/')[1:]:
            if part not in current.children:
                return None  # 路径不存在
            current = current.children[part]  # 向下遍历
        return current

    def _compute_meta(self, node):
        """
        ⭐⭐⭐ 动态规划核心算法：计算节点元数据（记忆化递归） ⭐⭐⭐
        
        *** 动态规划算法具体实现位置 ***
        
        算法类型：记忆化搜索 (Memoization) - 动态规划的Top-Down方法
        
        算法原理：
            1. 状态定义：
               dp[node] = 节点node及其子树的元数据（包含总大小size）
            
            2. 状态转移方程：
               if node.is_file:
                   dp[node] = {"size": node.size}  # 基础情况
               else:
                   dp[node] = {"size": sum(dp[child] for child in node.children)}
            
            3. 记忆化：
               - 首次计算时存入meta_cache
               - 后续直接从meta_cache返回（O(1)）
            
            4. 递归边界：
               - 文件节点：直接返回自身大小（不再递归）
               - 目录节点：递归累加所有子节点大小
        
        动态规划特性分析：
            ✓ 最优子结构：目录大小 = 所有子节点大小之和
            ✓ 重叠子问题：多次查询同一节点会重复计算
            ✓ 无后效性：子节点大小不受父节点影响
        
        性能分析：
            无缓存：
                - 每次查询都递归遍历整棵子树
                - 时间复杂度: O(n)，n为子树节点数
                - 查询m次: O(m * n)
            
            有缓存（动态规划）：
                - 首次查询: O(n)
                - 后续查询: O(1)
                - 查询m次: O(n + m) ≈ O(n)
                - 优化比例: (m * n) / n = m 倍
        
        参数：
            node: DirNode - 要计算元数据的节点
        
        返回值：
            dict - 元数据字典，例如 {"size": 1234}
        
        缓存策略：
            - 使用节点对象作为字典键（对象引用，O(1)哈希）
            - 存储完整元数据字典（便于扩展更多字段）
        
        示例：
            树结构：
                root (目录)
                ├── file_0.txt (100 bytes)
                └── dir_1 (目录)
                    ├── file_1.txt (200 bytes)
                    └── file_2.txt (300 bytes)
            
            计算过程（后序遍历）：
                1. _compute_meta(file_0.txt) → {"size": 100}  [存入缓存]
                2. _compute_meta(file_1.txt) → {"size": 200}  [存入缓存]
                3. _compute_meta(file_2.txt) → {"size": 300}  [存入缓存]
                4. _compute_meta(dir_1) → {"size": 500}       [存入缓存]
                5. _compute_meta(root) → {"size": 600}        [存入缓存]
            
            后续查询：
                _compute_meta(root) → 直接返回缓存 {"size": 600}  [O(1)]
        """
        # DP关键步骤1：检查缓存（避免重复计算）
        if node in self.meta_cache:
            return self.meta_cache[node]  # 缓存命中，O(1)返回
        
        # DP关键步骤2：计算当前状态（递归）
        if node.is_file:
            # 基础情况：文件节点直接返回大小
            meta = {"size": node.size}
        else:
            # 递归情况：目录节点累加所有子节点大小
            # 状态转移方程: dp[node] = sum(dp[child])
            meta = {"size": sum(self._compute_meta(c)["size"] for c in node.children.values())}
        
        # DP关键步骤3：存储结果（记忆化）
        self.meta_cache[node] = meta
        
        return meta

    def query(self, path):
        """
        查询接口：获取路径对应的元数据
        
        这是用户调用的主要接口，内部调用动态规划算法
        
        执行流程：
            1. 检查路径缓存 (path_cache)
               - 命中：直接获取节点对象
               - 未命中：调用_resolve_path()解析路径 → 存入缓存
            
            2. 调用_compute_meta()计算元数据（动态规划）
               - 内部自动处理缓存逻辑
               - 返回元数据字典
        
        参数：
            path: str - 路径字符串
        
        返回值：
            dict - 元数据字典，如 {"size": 1234}
            None - 路径不存在
        
        性能分析：
            首次查询路径: O(d + n)
                - O(d): 路径解析
                - O(n): 元数据计算（递归遍历子树）
            
            后续查询同一路径: O(1)
                - 路径缓存命中: O(1)
                - 元数据缓存命中: O(1)
        
        示例：
            >>> cache.query("/dir_0/file_1.txt")
            {"size": 567}
            
            >>> cache.query("/dir_0")  # 目录
            {"size": 1234}  # 包含所有子文件的总大小
        """
        # 第一层缓存：路径缓存
        if path not in self.path_cache:
            node = self._resolve_path(path)
            if not node:
                return None  # 路径不存在
            self.path_cache[path] = node
        
        # 第二层缓存：元数据缓存（动态规划）
        return self._compute_meta(self.path_cache[path])
    
    def invalidate(self, node=None):
        """
        缓存失效方法：树结构变化后清理缓存
        
        触发场景：
            - 文件大小修改
            - 节点增加/删除
            - 节点移动
        
        失效策略：
            - 递归失效指定节点及其所有子节点
            - 清除路径缓存和元数据缓存
            - 保证数据一致性（下次查询重新计算）
        
        参数：
            node: DirNode - 起始节点（默认为根节点）
        
        时间复杂度：O(n)，n为子树节点数
        
        设计权衡：
            - 简单策略：全部失效（当前实现）
            - 优化策略：仅失效受影响的路径（需维护依赖关系）
        
        示例：
            修改文件大小后：
            >>> file_node.size = 2000
            >>> cache.invalidate()  # 清空所有缓存
            >>> cache.query("/")    # 重新计算根目录大小
        """
        if node is None:
            node = self.root
        
        # 失效元数据缓存（动态规划缓存）
        if node in self.meta_cache:
            del self.meta_cache[node]
        
        # 递归失效所有子节点
        for child in node.children.values():
            self.invalidate(child)
        
        # 失效路径缓存
        path = node.path
        if path in self.path_cache:
            del self.path_cache[path]


# =====================================================================
#                         树生成与可视化功能
# =====================================================================

def generate_complex_tree(root, depth=5, branches=5, file_ratio=0.8, target_paths=100):
    """
    生成平衡且可控的多层树结构（用于测试）
    
    算法特点：
        - 深度优先构建 (DFS)
        - 动态配额控制（避免路径爆炸）
        - 自适应文件比例（深层更多文件）
    
    参数说明：
        root: DirNode - 根节点对象
        depth: int - 最大深度（从根节点开始计数，根为第0层，限制1-10层）
        branches: int - 每层目标子节点数（会动态调整）
        file_ratio: float - 文件占比（0.0-1.0）
        target_paths: int - 目标路径总数（自动调整生成策略）
    
    返回值：
        list - 所有生成路径的列表（包括根节点）
    
    深度限制逻辑：
        - 过小（<1）: 自动调整为1层
        - 过大（>10）: 自动限制为10层
        - 合理范围：自动提示并调整
    """
    
    # 深度参数验证：限制在1-10层范围内（防止过深树导致性能问题）
    if depth < 1:
        depth = 1
        print(f"⚠️  深度参数过小，已自动调整为 {depth} 层")
    elif depth > 10:
        depth = 10
        print(f"⚠️  深度参数过大，已自动限制为 {depth} 层")
    
    class TreeBuilder:
        """
        树构建器类（封装构建逻辑，符合OOP设计原则）
        
        设计模式：构建器模式 (Builder Pattern)
        - 分离复杂对象的构建逻辑
        - 支持灵活配置
        
        职责：
            - 管理构建状态（路径计数、配额分配）
            - 执行递归构建（深度控制、节点生成）
            - 收集构建结果（路径列表）
        """
        def __init__(self, root, max_depth, file_ratio, target_paths):
            self.root = root
            self.max_depth = max_depth
            self.file_ratio = file_ratio
            self.target_paths = target_paths
            self.current_paths = 1  # 根节点已存在
            self.all_paths = [root.path]
        
        def build(self, node, current_depth, remaining_quota):
            """
            递归构建树（深度优先搜索DFS）
            
            算法流程：
                1. 检查终止条件（深度或配额）
                2. 动态计算子节点数（深度衰减）
                3. 循环生成子节点（文件/目录自适应）
                4. 递归构建子目录（传递配额）
                5. 提前终止（达到目标路径数）
            
            参数说明：
                node: DirNode - 当前节点
                current_depth: int - 当前深度（从0开始）
                remaining_quota: int - 当前分支剩余可分配的路径配额
            
            终止条件：
                - current_depth > max_depth: 达到最大深度
                - remaining_quota <= 0: 配额用尽
                - current_paths >= target_paths: 达到目标节点数
            
            动态调整策略：
                1. 深度衰减：深层节点减少分支数
                   depth_factor = 1 - (current_depth / max_depth) * 0.5
                   效果：根层系数1.0，最深层系数0.5
                
                2. 文件比例递增：深层节点更多文件
                   adjusted_ratio = base_ratio + depth_ratio * 0.2
                   效果：越深文件越多，模拟真实文件系统
            
            配额分配算法：
                child_quota = (remaining_quota - num_children) / (num_children - i)
                效果：平均分配剩余配额给未处理的子节点
            """
            # 终止条件1：深度限制
            if current_depth > self.max_depth or remaining_quota <= 0:
                return
            
            # 动态计算子节点数（深度衰减策略）
            # 公式：base = branches × (1 - depth_ratio × 0.5)
            # 效果：深层节点自动减少分支，避免路径爆炸
            depth_factor = 1 - (current_depth / self.max_depth) * 0.5
            base_children = max(2, int(branches * depth_factor))
            num_children = min(base_children, remaining_quota)
            
            for i in range(num_children):
                # 自适应文件比例（深层更多文件）
                # 公式：ratio = base_ratio + depth_ratio × 0.2（最高0.95）
                # 效果：根层70%文件，最深层90%文件（更接近真实场景）
                adjusted_file_ratio = min(0.95, self.file_ratio + (current_depth / self.max_depth) * 0.2)
                is_file = random.random() < adjusted_file_ratio
                
                # 生成节点信息（命名规范：类型_深度_索引）
                name = f"{'file' if is_file else 'dir'}_{current_depth}_{i}{'.txt' if is_file else ''}"
                path = f"{node.path}/{name}" if node.path != '/' else f"/{name}"
                child = DirNode(name, path, is_file)
                
                # 文件节点随机分配大小（100-1000字节）
                if is_file:
                    child.size = random.randint(100, 1000)
                
                # 添加到树结构
                node.add_child(child)
                self.all_paths.append(path)
                self.current_paths += 1
                
                # 递归构建子目录（配额平均分配）
                if not is_file and current_depth < self.max_depth:
                    # 计算子节点配额：(剩余配额 - 当前层节点数) / 剩余兄弟节点数
                    child_quota = (remaining_quota - num_children) // max(1, num_children - i)
                    self.build(child, current_depth + 1, child_quota)
                
                # 终止条件2：达到目标路径数
                if self.current_paths >= self.target_paths:
                    return
        
        def get_paths(self):
            """获取所有生成的路径列表"""
            return self.all_paths
    
    # 使用构建器对象执行构建
    builder = TreeBuilder(root, depth, file_ratio, target_paths)
    initial_quota = target_paths - 1  # 减去根节点
    builder.build(root, current_depth=0, remaining_quota=initial_quota)
    
    return builder.get_paths()


def print_tree(node, prefix="", is_last=True):
    """
    递归打印目录树结构（完整显示，无深度限制）
    
    算法类型：深度优先搜索 (DFS) + 前序遍历
    
    显示内容：
        - 节点名称
        - 类型（文件/目录）
        - 文件大小或子节点数
    
    格式说明：
        - "└── " 表示最后一个子节点
        - "├── " 表示中间子节点
        - "│   " 表示连接线
        - "    " 表示空白（最后分支后）
    
    参数：
        node: DirNode - 当前节点
        prefix: str - 前缀字符串（用于缩进）
        is_last: bool - 是否为父节点的最后一个子节点
    
    时间复杂度：O(n)，n为节点总数
    空间复杂度：O(h)，h为树高（递归栈深度）
    
    示例输出：
        root (目录)
        ├── dir_0_0 (目录)
        │   ├── file_1_0.txt (文件)
        │   │   大小: 567 bytes
        │   └── file_1_1.txt (文件)
        │       大小: 234 bytes
        └── file_0_1.txt (文件)
            大小: 890 bytes
    """
    # 根据位置选择连接符
    connector = "└── " if is_last else "├── "
    type_str = '文件' if node.is_file else '目录'
    print(f"{prefix}{connector}{node.name} ({type_str})")
    
    # 显示详细信息（缩进对齐）
    if node.is_file:
        print(f"{prefix}{'    ' if is_last else '│   '}大小: {node.size} bytes")
    else:
        print(f"{prefix}{'    ' if is_last else '│   '}子节点数: {len(node.children)}")
    
    # 递归打印所有子节点（DFS）
    children = list(node.children.values())
    for i, child in enumerate(children):
        # 计算新的前缀（继承父节点的缩进）
        new_prefix = prefix + ("    " if is_last else "│   ")
        new_is_last = i == len(children) - 1
        print_tree(child, new_prefix, new_is_last)


# =====================================================================
#                          性能测试功能
# =====================================================================

def test_cache_effect(cache_system, test_paths, iterations=100, num_runs=3):
    """
    缓存优化效果测试（验证动态规划的性能提升）
    
    测试内容：
        1. 无缓存模式性能基准（关闭动态规划）
        2. 有缓存模式性能对比（启用动态规划）
        3. 缓存命中率统计
        4. 准确性验证（有/无缓存结果一致性）
        5. 树变化后失效机制验证
    
    参数说明：
        cache_system: LinkedCacheSystem - 缓存系统实例
        test_paths: list - 测试路径列表
        iterations: int - 每轮重复查询次数
        num_runs: int - 测试轮数（取平均值）
    
    返回值：
        dict - 测试结果统计（平均值）
    
    性能指标：
        - 无缓存耗时：每次都重新计算（O(m * n)）
        - 有缓存耗时：首次计算后复用（O(n + m)）
        - 耗时减少比例：(无缓存 - 有缓存) / 无缓存 * 100%
        - 路径缓存命中率：路径缓存命中次数 / 总查询次数
        - 元数据缓存命中率：元数据缓存命中次数 / 总查询次数
        - 准确性验证结果：有/无缓存结果是否一致
    
    测试逻辑：
        阶段1: 计算基准结果（无缓存，黄金标准）
        阶段2: 无缓存模式性能测试（每次清空缓存）
        阶段3: 有缓存模式性能测试（预热后复用）
        阶段4: 树变化后失效机制验证
    """
    results = []
    
    for run in range(num_runs):
        # ===== 阶段1：计算基准结果（无缓存，作为准确性黄金标准） =====
        baseline = {}
        cache_system.path_cache.clear()
        cache_system.meta_cache.clear()
        cache_system.path_cache[cache_system.root.path] = cache_system.root
        
        for path in test_paths:
            result = cache_system.query(path)
            if result is not None:
                baseline[path] = copy.deepcopy(result)  # 深度拷贝避免引用污染

        # ===== 阶段2：无缓存模式性能测试 =====
        
        no_cache_time = 0.0
        start = time.perf_counter()
        for _ in range(iterations):
            # 每次清空缓存，强制重新计算（模拟无 DP情况）
            cache_system.path_cache.clear()
            cache_system.meta_cache.clear()
            cache_system.path_cache[cache_system.root.path] = cache_system.root
            for path in test_paths:
                cache_system.query(path)
        no_cache_time = time.perf_counter() - start

        # ===== 阶段3：有缓存模式性能测试（DP优化） =====
        # 预热缓存（首次查询建立缓存，后续复用）
        for path in test_paths:
            cache_system.query(path)
        
        # 统计命中率
        path_hits = 0
        meta_hits = 0
        total = len(test_paths) * iterations
        
        with_cache_time = 0.0
        start = time.perf_counter()
        for _ in range(iterations):
            for path in test_paths:
                # 检查路径缓存命中
                if path in cache_system.path_cache:
                    path_hits += 1
                
                # 检查元数据缓存命中（DP缓存）
                node = cache_system.path_cache.get(path)
                if node and node in cache_system.meta_cache:
                    meta_hits += 1
                
                # 执行查询并验证准确性
                result = cache_system.query(path)
                if path in baseline:
                    assert result == baseline[path], \
                        f"准确性验证失败: {path} 有缓存结果 {result} != 基准 {baseline[path]}"
        with_cache_time = time.perf_counter() - start

        # ===== 阶段4：树变化与失效机制验证 =====
        change_count = 0
        accuracy_after_change = True
        
        try:
            # 找到一个文件节点进行修改
            file_nodes = [n for p, n in cache_system.path_cache.items() if n.is_file]
            if file_nodes:
                file_node = random.choice(file_nodes)
                old_size = file_node.size
                file_node.size = random.randint(2000, 3000)  # 修改为明显不同的值
                change_count += 1
                
                # 失效缓存（清空DP缓存）
                cache_system.invalidate()
                
                # 重新查询验证（应获取新值）
                new_result = cache_system.query(file_node.path)
                assert new_result == {"size": file_node.size}, \
                    f"失效后准确性失败: 期望 {file_node.size}，实际 {new_result['size']}"
                
                # 验证父节点（根）的大小也更新
                root_result = cache_system.query("/")
                
                # 简化验证：重新计算预期值
                def calc_size(node):
                    if node.is_file:
                        return node.size
                    return sum(calc_size(c) for c in node.children.values())
                
                expected_root_size = calc_size(cache_system.root)
                assert root_result["size"] == expected_root_size, \
                    f"根节点准确性失败: 期望 {expected_root_size}，实际 {root_result['size']}"
        
        except AssertionError as e:
            accuracy_after_change = False
            print(f"警告：准确性验证失败 - {e}")

        # ===== 收集本轮测试结果 =====
        run_result = {
            "无缓存耗时(秒)": round(no_cache_time, 4),
            "有缓存耗时(秒)": round(with_cache_time, 4),
            "耗时减少比例(%)": round((no_cache_time - with_cache_time) / no_cache_time * 100, 2) if no_cache_time > 0 else 0,
            "路径缓存命中率(%)": round(path_hits / total * 100, 2),
            "元数据缓存命中率(%)": round(meta_hits / total * 100, 2),
            "树变化数": change_count,
            "变化后准确性": "通过" if accuracy_after_change else "失败"
        }
        results.append(run_result)

    # ===== 计算平均结果 =====
    avg_result = {}
    for key in results[0].keys():
        if isinstance(results[0][key], (int, float)):
            avg_result[key] = round(sum(r[key] for r in results) / num_runs, 
                                   4 if "耗时" in key else 2)
        elif key == "变化后准确性":
            avg_result[key] = "通过" if all(r[key] == "通过" for r in results) else "失败"
        else:
            avg_result[key] = sum(r[key] for r in results) // num_runs

    return avg_result

def test_no_cache_performance(cache_system, test_paths, iterations=100):
    """
    无缓存版本性能测试：模拟每次查询都重新计算的情况
    
    参数：
        cache_system: LinkedCacheSystem - 缓存系统实例
        test_paths: list - 测试路径列表
        iterations: int - 重复查询次数
    
    返回：
        float - 平均每次查询耗时（秒）
    """
    total_time = 0.0
    total_queries = len(test_paths) * iterations
    
    for _ in range(iterations):
        for path in test_paths:
            # 每次查询前都清除缓存，模拟无缓存情况
            cache_system.path_cache.clear()
            cache_system.meta_cache.clear()
            cache_system.path_cache[cache_system.root.path] = cache_system.root
            
            # 测量单次查询时间
            start = time.perf_counter()
            cache_system.query(path)
            elapsed = time.perf_counter() - start
            total_time += elapsed
    
    average_time = total_time / total_queries
    return average_time


# =====================================================================
#                      主程序：完整测试流程
# =====================================================================

if __name__ == "__main__":
    print("=" * 70)
    print("联动缓存系统 - 动态规划性能测试与验证")
    print("=" * 70)
    
    # ===== 步骤1：构建测试目录树 =====
    print("\n【步骤1】构建测试目录树...")
    root = DirNode("root", "/")
    cache = LinkedCacheSystem(root)
    
    # ===== 配置区：灵活设置参数 =====
    TREE_DEPTH = 6          # 树深度（1-10层，可自由修改）
    TREE_BRANCHES = 3       # 每层分支数
    FILE_RATIO = 0.7        # 文件占比
    TARGET_PATHS = 100      # 目标路径数
    
    test_paths = generate_complex_tree(
        root, 
        depth=TREE_DEPTH,
        branches=TREE_BRANCHES,
        file_ratio=FILE_RATIO,
        target_paths=TARGET_PATHS
    )
    
    print(f"✅ 成功生成 {len(test_paths)} 个路径节点")
    
    # # ===== 步骤2：验证深度 =====
    # print("\n【步骤2】验证深度控制...")
    # max_depth_actual = max(len(path.split('/')) - 1 for path in test_paths if path != '/')
    # print(f"✅ 设置深度: {TREE_DEPTH} 层")
    # print(f"✅ 实际深度: {max_depth_actual} 层")
    
    # if max_depth_actual >= TREE_DEPTH:
    #     print("✅ 深度控制正常！已达到目标深度")
    # else:
    #     print("⚠️  警告：深度未达标，可能需要调整参数")
    
    # # ===== 步骤3：统计树结构信息 =====
    # print("\n【步骤3】树结构统计信息...")
    # file_count = sum(1 for p in test_paths if '.txt' in p)
    # dir_count = len(test_paths) - file_count
    # actual_file_ratio = file_count / len(test_paths) * 100
    
    # print(f"  - 文件节点: {file_count} 个")
    # print(f"  - 目录节点: {dir_count} 个")
    # print(f"  - 文件占比: {actual_file_ratio:.1f}% （期望: {FILE_RATIO*100:.0f}%）")
    
    # # ===== 步骤4：打印完整目录树结构 =====
    # print("\n【步骤4】目录树完整结构...")
    # print(f"  ℹ️  即将打印 {len(test_paths)} 个节点（完整显示）")
    # print("-" * 70)
    
    # print_tree(root)  # 完整打印，无深度限制
    
    # print("-" * 70)
    # print("  ✅ 打印完成！")
    
    # # ===== 步骤5：执行性能测试（验证DP优化效果） =====
    # print("\n【步骤5】执行缓存优化效果测试（动态规划性能验证）...")
    # print("  测试配置：")
    # print(f"    - 测试路径数: {len(test_paths)}")
    # print(f"    - 每轮查询次数: 100")
    # print(f"    - 测试轮数: 3（取平均值）")
    # print("  测试中...")
    
    # result = test_cache_effect(cache, test_paths, iterations=100, num_runs=3)
    
    # # ===== 步骤6：输出测试结果 =====
    # print("\n" + "=" * 70)
    # print("【测试结果】动态规划缓存优化效果验证（平均值）")
    # print("=" * 70)
    
    # for key, value in result.items():
    #     if "耗时" in key:
    #         print(f"  {key:20s}: {value:8.4f}")
    #     elif "%" in key:
    #         print(f"  {key:20s}: {value:8.2f}")
    #     else:
    #         print(f"  {key:20s}: {value}")
    
    # print("=" * 70)
    
    # # ===== 步骤7：性能分析总结 =====
    # print("\n【性能分析总结】")
    # if result["耗时减少比例(%)"] > 50:
    #     print(f"✅ 优秀！动态规划使耗时减少 {result['耗时减少比例(%)']}%")
    # elif result["耗时减少比例(%)"] > 30:
    #     print(f"✅ 良好！动态规划使耗时减少 {result['耗时减少比例(%)']}%")
    # else:
    #     print(f"⚠️  缓存效果一般，减少 {result['耗时减少比例(%)']}%")
    
    # print(f"  - 路径缓存命中率: {result['路径缓存命中率(%)']}%")
    # print(f"  - 元数据缓存命中率: {result['元数据缓存命中率(%)']}%（DP核心指标）")
    # print(f"  - 准确性验证: {result['变化后准确性']}")
    
    # print("\n动态规划优化验证完成！✅")

    # ===== 新增测试任务：无缓存性能测试 =====
    print("\n【新增测试】无缓存版本性能测试...")
    print("  测试配置：")
    print(f"    - 测试路径数: {len(test_paths)}")
    print(f"    - 查询次数: 100轮")
    
    # 执行无缓存性能测试
    no_cache_avg_time = test_no_cache_performance(cache, test_paths, iterations=100)
    
    print(f"\n  测试结果：")
    print(f"    - 无缓存平均查询时间: {no_cache_avg_time*1000:.4f} ms")
    
    # 如果你想查看与有缓存版本的对比，可以执行一次有缓存测试
    # 预热缓存
    for path in test_paths:
        cache.query(path)
    
    # 测试有缓存情况下的查询时间
    start = time.perf_counter()
    for _ in range(100):
        for path in test_paths:
            cache.query(path)
    with_cache_total_time = time.perf_counter() - start
    with_cache_avg_time = with_cache_total_time / (len(test_paths) * 100)
    
    print(f"    - 有缓存平均查询时间: {with_cache_avg_time*1000:.4f} ms")
    if with_cache_avg_time > 0:
        print(f"    - 性能提升倍数: {no_cache_avg_time/with_cache_avg_time:.2f}x")