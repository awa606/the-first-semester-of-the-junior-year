# -*- coding: utf-8 -*-
# ###############################
# 算法2-1 双亲表示法定义
# 核心思想：顺序存储结构，每个节点除了存储自身数据外，还存储其父节点在数组中的索引。
# 优点：查找指定节点的父节点非常方便，时间复杂度为O(1)。
# 缺点：查找指定节点的孩子需要遍历整个数组。
# ###############################
# 定义树中允许的最大节点数量，类似于 C 语言中的 #define MAX 100
MAX = 100

# 定义双亲表示法中的单个节点结构
class TNode:
    def __init__(self, data=None, parent=-1):
        """
        初始化一个节点。
        :param data: 节点存储的数据，例如目录名。
        :param parent: 指向其父节点在数组中的索引，根节点的父节点索引通常设为 -1。
        """


# 定义双亲表示法的树结构
class ParentTree:
    def __init__(self):
        """
        初始化一个基于双亲表示法的树。
        """
        # 使用列表推导式创建一个包含MAX个TNode实例的列表，作为存储树节点的数组。
       
        # 记录当前树中的节点数量，初始为0。
        

# ###############################
# 算法2-2 孩子表示法定义
# 核心思想：将每个节点的孩子们组织成一个单链表。结构本身由一个节点数组和一个孩子链表共同构成。
# 优点：查找指定节点的孩子非常方便。
# 缺点：查找指定节点的父节点需要遍历整个数组和所有孩子链表。
# ###############################

# 定义孩子链表中的节点结构
class ChildNode:
    
        """
        初始化一个孩子链表节点。
        :param child: 存储孩子节点在主节点数组中的索引。
        :param next_node: 指向下一个兄弟节点（即同一个父节点的下一个孩子）。
        """
        
        

# 定义主数组中的节点结构
class DataNode:
    def __init__(self, data=None, first_child=None):
        """
        初始化一个主数组中的数据节点。
        :param data: 节点存储的数据。
        :param first_child: 指向该节点的第一个孩子节点（ChildNode）。
        """
       

# 定义孩子表示法的树结构
class ChildTree:
    def __init__(self):
        """
        初始化一个基于孩子表示法的树。
        """
        # 存储所有树节点的顺序表（主数组）。
       
        # 根节点在主数组中的索引，-1表示空树。
       
        # 树中当前的节点总数。
      
# ###############################
# 算法2-3 孩子兄弟表示法定义
# 核心思想：每个节点包含两个指针，一个指向其第一个孩子，另一个指向其下一个兄弟。
# 这种表示法巧妙地将任意树转换为了一个二叉树结构，便于使用二叉树的算法进行处理。
# 优点：结构灵活，方便进行插入、删除等操作，并且能与二叉树的算法很好地结合。
# ###############################
# 定义孩子兄弟表示法的树节点类
class Tnode:
    def __init__(self, data=None):
        """
        初始化一个孩子兄弟表示法的节点。
        :param data: 节点存储的数据。
        """
        self.data = data
        # 指向该节点的第一个孩子节点。
        self.firstchild = None
        # 指向该节点的下一个兄弟节点。
        self.nextsibling = None

# ###############################
# 主函数，用于演示三种树的表示方法
# ###############################
def main():
    print("===== 演示双亲表示法 =====")
    # 1. 使用双亲表示法创建目录树
    # 结构: /
    #      ├── home
    #      └── usr
    parent_tree = ParentTree()
    
    # 添加根目录 (/)，其父节点索引为-1，自身在数组索引0处
    parent_tree.tree[0].data = "/"
    parent_tree.tree[0].parent = -1
    parent_tree.nodenum = 1
    
    # 添加子目录 "home"，其父节点是根目录（索引为0），自身在数组索引1处
    parent_tree.tree[1].data = "home"
    parent_tree.tree[1].parent = 0
    parent_tree.nodenum = 2

    # 添加子目录 "usr"，其父节点也是根目录（索引为0），自身在数组索引2处
    parent_tree.tree[2].data = "usr"
    parent_tree.tree[2].parent = 0
    parent_tree.nodenum = 3

    # 遍历并展示树中所有节点的信息
    print("双亲表示法节点信息：")
    for i in range(parent_tree.nodenum):
        node = parent_tree.tree[i]
        print(f"索引{i}: 目录名={node.data}, 父节点索引={node.parent}")

    print("\n===== 演示孩子表示法 =====")
    # 2. 使用孩子表示法创建相同的目录树

    
    # 在索引0处添加根目录 (/)
    
    # 在索引1处添加子目录 "home"
 
    
    # 将 "home" 添加为根目录的第一个孩子
     # child=1 指向 nodes[1]
    
    # 在索引2处添加子目录 "usr"
    
    
    # 将 "usr" 添加为根目录的第二个孩子，链接到 "home" 的后面
    # child=2 指向 nodes[2]
    
    # 遍历并展示根目录的所有子目录
    print("根目录的子目录：")
    current_child_node = child_tree.nodes[child_tree.root].FirstChild
    while current_child_node:
        # 通过孩子链表中的索引找到主数组中的节点数据
        child_index = current_child_node.Child
        print(child_tree.nodes[child_index].data)
        current_child_node = current_child_node.next # 移动到下一个兄弟节点

    print("\n===== 演示孩子兄弟表示法 =====")
    # 3. 使用孩子兄弟表示法创建相同的目录树
        # 创建根节点
       # 创建子节点 "home"
        # 创建子节点 "usr"
    
    # 构建树的链接关系
    # 根节点的第一个孩子是 "home"
    root.firstchild = home
    # "home" 的下一个兄弟是 "usr"
    home.nextsibling = usr
    
    # 定义一个先序遍历函数来可视化孩子兄弟表示法构建的树
    def pre_order(node, depth=0):
        if node:
            # 打印当前节点，使用缩进表示层级
            print("  " * depth + f"└── {node.data}")
            # 递归遍历第一个孩子（进入下一层）
            
            # 递归遍历下一个兄弟（保持在当前层）
           
            
    print("目录树结构（通过孩子兄弟表示法遍历）：")
    pre_order(root)

# 当该脚本作为主程序运行时，执行main函数
if __name__ == "__main__":
    main()
