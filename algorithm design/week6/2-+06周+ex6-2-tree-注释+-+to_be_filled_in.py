# -*- coding: utf-8 -*-
"""
Created on Thu Oct 01 18:17:58 2025

@author: Administrator
"""

from datetime import datetime  # 用于模拟文件/目录的修改时间
from typing import Dict, Any, Optional, List  # 类型提示，增强代码可读性

class Node:
    """
    节点类：表示文件或目录（模拟Linux树结构，Win兼容纯/分隔符）
    :param name: 节点名称（文件名或目录名）
    :param is_dir: 布尔值，标识是否为目录（True=目录，False=文件）
    :param size: 文件大小（字节），目录默认为0
    :param mtime: 修改时间（datetime对象），默认为当前时间
    :param children: 子节点列表（仅目录有效），文件为空列表
    """
    def __init__(self, name: str, is_dir: bool = False, size: int = 0, mtime: datetime = None, children: list = None):
        self.name = name  # 节点名称
        self.is_dir = is_dir  # 是否为目录标志
        self.size = size  # 文件有大小，目录大小为0
        self.mtime = mtime or datetime.now()  # 修改时间，默认当前时间
        self.children = children or []  # 子节点列表（仅目录），默认空列表

class DirectoryTree:
    """
    目录树类：使用自底向上动态规划计算目录元数据，通过缓存优化避免重复遍历
    核心功能：模拟Linux的du命令（统计大小）+ find命令（统计文件数）
    适用场景：Win/Linux跨平台，纯内存模拟，无需真实文件系统
    """
    def __init__(self):
        self.root: Optional[Node] = None  # 根节点（虚拟根，name=""，模拟/）
        # DP缓存：路径字符串 -> 元数据字典 {'mtime': datetime, 'file_count': int, 'total_size': int}
        # 作用：存储已计算的子树结果，避免重复递归遍历（动态规划核心）
        self.cache: Dict[str, Dict[str, Any]] = {}

    def build_sample_tree(self):
        """
        构建示例树：模拟Linux目录结构 /home/user/docs/a.txt, b.txt 等
        树结构：根("") -> home -> user -> [docs(a.txt, b.txt), image.png]
        """
        now = datetime.now()  # 当前时间，用于所有节点的mtime
        
        # 创建文件节点（叶子节点，动态规划的基例）
        a_txt = Node("a.txt", is_dir= False, size=1024, mtime=now)
        b_txt = Node("b.txt", is_dir= False, size=512, mtime=now)
        image_png = Node("image.png", size=2048, mtime=now)

        # 创建子目录 docs，包含两个文件
        docs = Node("docs", is_dir= True, children=[a_txt, b_txt])
        
        # 创建目录 user，包含docs子目录和image.png文件
        user = Node("user", is_dir= True, children=[docs, image_png])
                
        # 创建目录 home，包含user子目录
        home = Node("home", is_dir= True, children=[user])
        
        # 创建虚拟根节点（name=""，模拟Linux根目录/），包含home
        self.root = Node("", is_dir= True, children=[home])
        
        
        print("示例树构建完成：根 -> home -> user (docs/a.txt, b.txt; image.png)")

    def _get_node_by_path(self, components: List[str], node: Node, index: int = 0) -> Optional[Node]:
        """
        辅助方法：根据路径组件列表递归查找节点（模拟Linux find命令）
        递归策略：从根节点开始，逐级匹配路径组件，找到目标节点
        
        :param components: 路径拆分列表，如 ['home', 'user', 'docs']
        :param node: 当前正在检查的节点
        :param index: 当前需要匹配的路径组件索引
        :return: 匹配的节点对象，若不存在返回None
        """
        # 基例：所有路径组件已匹配完，返回当前节点
        if index == len(components):
            return node
        
        # 边界：当前节点是文件（非目录），无法继续深入查找
        if not node.is_dir:
            return None
        
        # 递归：遍历当前节点的所有子节点，找匹配当前组件的孩子
        for child in node.children:
            if child.name == components[index]:
                return self._get_node_by_path(components, child, index+1)  # 孩子名称匹配当前路径组件
                # 递归查找下一级，index+1移动到下一个路径组件
                
        
        # 未找到匹配：当前节点的所有孩子都不匹配
        return None

    def get_metadata(self, path: str) -> Dict[str, Any]:
        """
        核心方法：使用自底向上动态规划查询目录元数据
        策略：先检查缓存（O(1)命中），若无缓存则后序遍历计算并缓存结果
        
        :param path: 查询路径，如 "home/user/docs"（相对根，/分隔，Win/Linux兼容）
        :return: 元数据字典 {'mtime': 最新修改时间, 'file_count': 文件总数, 'total_size': 总字节数}
        """
        path = path.strip().strip('/')  # 清理路径首尾空格和/
        if not path:
            path = ""  # 空路径表示根目录
        
        # 动态规划核心：检查缓存是否已计算过此路径（重叠子问题复用）
        if path not in self.cache:
            # 缓存未命中：需要计算
            components = [comp for comp in path.split('/') if comp]
              # 拆分路径为组件列表，过滤空字符串
            node = self._get_node_by_path(components, self.root)  # 查找目标节点
            if not node:
                raise ValueError(f"路径 {path} 不存在")  # 路径无效，抛出异常
            
            # 自底向上计算元数据（后序遍历：先子后父）
            metadata = self._compute_metadata(node, path)
            self.cache[path] = metadata  # 存入缓存，下次直接O(1)返回
            print(f"计算路径 {path} 的元数据：{metadata}")
            
        else:
            print(f"从缓存中获取路径 {path} 的元数据：{self.cache[path]}")
            # 缓存命中：直接返回已计算结果（动态规划优化，避免重复遍历子树）
            
        
        return self.cache[path]

    def _compute_metadata(self, node: Node, path: str) -> Dict[str, Any]:
        """
        核心算法：自底向上动态规划计算元数据（后序遍历+状态聚合）
        递归策略：
        - 文件（叶子）：基例，直接返回自身属性
        - 目录：递归计算所有孩子元数据，聚合结果（max mtime, sum count/size）
        
        :param node: 当前节点
        :param path: 当前路径（用于生成子路径缓存键，/分隔）
        :return: 元数据字典
        """
        if not node.is_dir:
            # 基例：文件节点（叶子），直接返回自身元数据
            return {
                'mtime': node.mtime,  # 文件修改时间
                'file_count': 1,  # 一个文件
                'total_size': node.size  # 文件大小
            }
        
        # 递归情况：目录节点，自底向上聚合所有子节点元数据
        max_mtime = node.mtime  # 初始化：目录自身修改时间（后续取子树最大）
        file_count = 0  # 累计文件总数
        total_size = 0  # 累计总字节数
        
        for child in node.children:

            # 生成子路径缓存键（手动/拼接，避免os.path.join Win \分隔符bug）
            child_path = f"{path}/{child.name}".strip('/')  # 如 "home/user" + "docs" -> "home/user/docs"

            
            # 递归获取子节点元数据（触发子计算或缓存命中，体现动态规划重叠子问题）
            child_meta = self._compute_metadata( child_path)
            
            
            # 状态转移：聚合子元数据到当前目录
            max_mtime = max(max_mtime, child_meta['mtime'])  # 取子树最新修改时间（模拟du行为）
            file_count += child_meta['file_count']  # 累加子树文件数（模拟find | wc -l）
            total_size += child_meta['total_size']  # 累加子树总大小（模拟du -s）
                    
        # 返回目录聚合结果（注意：目录本身不计入file_count/size，仅聚合子树）
        return {
            'mtime': max_mtime,  # 子树最新修改时间
            'file_count': file_count,  # 子树总文件数
            'total_size': total_size  # 子树总字节数
        }

# 使用示例：演示动态规划缓存优化效果
if __name__ == "__main__":
    tree = DirectoryTree()
    tree.build_sample_tree()  # 构建示例树：root -> home -> user -> [docs, image.png]
    
    # 首次查询：全树自底向上计算，填充缓存（类似Linux: du -s /home/user）
    print("\n首次查询 home/user：")
    meta_user = tree.get_metadata("home/user")
    print(f"元数据: mtime={meta_user['mtime']}, file_count={meta_user['file_count']}, total_size={meta_user['total_size']}")
    # 预期输出：file_count=3 (a.txt, b.txt, image.png), total_size=800 (100+200+500)
    
    # 查询子路径：触发子树计算，但部分子节点已缓存（如docs的子文件a/b）
    print("\n查询子路径 home/user/docs：")
    meta_docs = tree.get_metadata("home/user/docs")
    print(f"元数据: mtime={meta_docs['mtime']}, file_count={meta_docs['file_count']}, total_size={meta_docs['total_size']}")
    # 预期输出：file_count=2 (a.txt, b.txt), total_size=300 (100+200)
    
    # 再次查询：缓存命中，O(1)直接返回，体现动态规划优化威力
    print("\n再次查询 home/user（缓存）：")
    meta_user2 = tree.get_metadata("home/user")
    print(f"元数据: mtime={meta_user2['mtime']}, file_count={meta_user2['file_count']}, total_size={meta_user2['total_size']}")
    # 调试输出："缓存命中"，无需重复遍历子树
    
    # 查看缓存内容：展示所有已计算路径的元数据（动态规划DP表）
    print("\n缓存内容：")
    for k, v in tree.cache.items():
        print(f"  '{k}': file_count={v['file_count']}, total_size={v['total_size']}")
    # 预期：包含 "home/user/docs/a.txt", "home/user/docs/b.txt", "home/user/docs", "home/user/image.png", "home/user" 等




# ===============================================================================================
 
# | Linux 命令                   | 功能                  | 代码对应                         
# | --------------------------   | ---------            | -------------------------------- |
# | du -sh /path                 | 递归统计目录总大小    | get_metadata(path)['total_size'] |
# | find /path -type f \| wc -l  | 统计文件总数          | get_metadata(path)['file_count'] |
# | stat /path                   | 查看修改时间          | get_metadata(path)['mtime']      |
# | du -ah --max-depth=1         | 列出子目录各自大小     | 遍历children调用get_metadata     |
# ================================================================================================


