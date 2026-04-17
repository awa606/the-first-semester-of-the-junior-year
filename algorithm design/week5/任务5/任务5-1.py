
import os


# 定义目录节点类
class DirNode(object):
    def __init__(self):
        self.name = '#'  # 目录名，'#'表示空目录节点
        self.LeftChild = None  # 左子目录
        self.RightChild = None  # 右子目录


# 定义目录树操作类
class DirTree(object):
    # 创建目录树的函数，递归方式构建
    def CreateDirTree(self, Root):
        dir_name = input('请输入目录名（#表示空目录，按示例结构输入：/ home user1 # # user2 # # usr # bin # python # #  ）->')
        if dir_name == '#':
            Root = None
        else:
            Root.name = dir_name
            print(f'创建[{dir_name}]的左子目录：')
            Root.LeftChild = DirNode()
            self.CreateDirTree(Root.LeftChild)
            print(f'创建[{dir_name}]的右子目录：')
            Root.RightChild = DirNode()
            self.CreateDirTree(Root.RightChild)

    # 先序遍历目录树（递归），并打印带层级缩进的目录结构
    def PreOrderTraverse(self, Root, level=0):
        if Root is not None:
            indent = '  ' * level
            self.VisitDirNode(Root, indent)
            self.PreOrderTraverse(Root.LeftChild, level + 1)
            self.PreOrderTraverse(Root.RightChild, level + 1)

    # 中序遍历目录树（递归），并打印带层级缩进的目录结构
    def InOrderTraverse(self, Root, level=0):
        if Root is not None:
            self.InOrderTraverse(Root.LeftChild, level + 1)
            indent = '  ' * level
            self.VisitDirNode(Root, indent)
            self.InOrderTraverse(Root.RightChild, level + 1)

    # 后序遍历目录树（递归），并打印带层级缩进的目录结构
    def PostOrderTraverse(self, Root, level=0):
        if Root is not None:
            self.PostOrderTraverse(Root.LeftChild, level + 1)
            self.PostOrderTraverse(Root.RightChild, level + 1)
            indent = '  ' * level
            self.VisitDirNode(Root, indent)

    # 访问目录节点函数，用于打印目录名，忽略表示空节点的'#'
    def VisitDirNode(self, DirNode, indent=''):
        if DirNode.name != '#':
            print(f'{indent}└── {DirNode.name}')、

    # 实际在 Linux 系统中创建目录结构，先序遍历方式（因为要先有父目录再创建子目录）
    def CreateDirsInLinux(self, Root, parent_path='/'):
        if Root is not None and Root.name != '#':
            current_path = os.path.join(parent_path, Root.name)
            try:
                os.mkdir(current_path)
                print(f'已创建目录：{current_path}')
            except FileExistsError:
                print(f'目录 {current_path} 已存在')
            self.CreateDirsInLinux(Root.LeftChild, current_path)
            self.CreateDirsInLinux(Root.RightChild, current_path)


if __name__ == "__main__":
    print("===== Linux 多级目录树创建工具 =====")
    print("目录结构示例：")
    print("         /")
    print("        / \\")
    print("       home usr")
    print("      /  \\   \\")
    print("     user1 user2 bin")
    print("                \\")
    print("                 python")
    print("输入示例（按先序遍历顺序，#表示空目录）：/ home user1 # # user2 # # usr # bin # python # #")
    print("----------------------------------")

    root_node = DirNode()
    dir_tree = DirTree()

    print("开始创建目录树（#表示空目录）：")
    dir_tree.CreateDirTree(root_node)

    print("\n===== 先序遍历目录树 =====")
    dir_tree.PreOrderTraverse(root_node)

    print("\n===== 中序遍历目录树 =====")
    dir_tree.InOrderTraverse(root_node)

    print("\n===== 后序遍历目录树 =====")
    dir_tree.PostOrderTraverse(root_node)

    # 询问是否在系统中实际创建目录
    create_choice = input("\n是否在系统中实际创建这些目录？(y/n) ").strip().lower()
    if create_choice == 'y':
        print("\n开始在系统中创建目录...")
        dir_tree.CreateDirsInLinux(root_node)
    else:
        print("已取消系统目录创建操作")