from typing import List, Optional


class DirNode:
    def __init__(self, name: str, parent: Optional["DirNode"] = None):
        self.name: str = name  # 目录名称
        self.parent: Optional[DirNode] = parent  # 父目录节点
        self.children: List[DirNode] = []  # 子目录节点列表


class SimpleFileSystem:
    def __init__(self):
        self.root: DirNode = DirNode(name="/")  # 根目录节点
        self.current_dir: DirNode = self.root  # 当前目录，初始为根目录

    def mkdir(self, dir_name: str) -> None:
        """在当前目录下创建新子目录"""
        # 检查子目录是否已存在
        for child in self.current_dir.children:
            if child.name == dir_name:
                print(f"目录 {dir_name} 已存在")
                return
        # 创建新目录节点
        new_dir = DirNode(name=dir_name, parent=self.current_dir)
        self.current_dir.children.append(new_dir)
        print(f"已创建目录: {dir_name}")

    
    def cd(self, dir_name: str) -> None:
        """切换当前目录"""
        if dir_name == "..":
            # 切换到父目录，根目录的父目录为自身
            self.current_dir = (
                self.current_dir.parent
                if self.current_dir.parent is not None
                else self.current_dir
            )
        else:
            # 查找子目录并切换
            found = False
            for child in self.current_dir.children:
                if child.name == dir_name:
                    self.current_dir = child
                    found = True
                    break
            if not found:
                print(f"目录 {dir_name} 不存在")

    def pwd(self) -> str:
        """返回当前目录的完整路径"""
        path_parts: List[str] = []
        current: Optional[DirNode] = self.current_dir
        # 从当前目录向上遍历至根目录
        while current is not None:
            path_parts.append(current.name)
            current = current.parent
            # 根目录的父目录为None，避免无限循环
            if current == self.root.parent:
                break
        # 反转列表并拼接路径
        path_parts.reverse()
        return "/".join(path_parts).replace("//", "/")  # 处理根目录拼接的特殊情况

    def ls(self) -> List[str]:
        """返回当前目录下的子目录名称列表"""
        return [child.name for child in self.current_dir.children]


# 测试代码
if __name__ == "__main__":
    fs = SimpleFileSystem()
    print("初始当前路径:", fs.pwd())  # 应输出 /
    fs.mkdir("home")
    fs.mkdir("etc")
    print("根目录内容:", fs.ls())  # 应输出 ['home', 'etc']
    fs.cd("home")
    print("切换到home后的路径:", fs.pwd())  # 应输出 /home
    fs.mkdir("user")
    print("home目录内容:", fs.ls())  # 应输出 ['user']
    fs.cd("..")
    print("切换回根目录后的路径:", fs.pwd())  # 应输出 /
    fs.cd("nonexistent")  # 应提示 目录 nonexistent 不存在
