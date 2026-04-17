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

    def mkdir_p(self, path: str) -> None:
        """通过绝对路径或相对路径递归创建多级目录（类似mkdir -p）"""
        # 确定起始目录
        if path.startswith("/"):
            current = self.root
        else:
            current = self.current_dir

        # 分割路径并过滤空值和"."
        path_parts = [p for p in path.split("/") if p not in ("", ".")]

        # 逐级创建目录
        for part in path_parts:
            if part == "..":
                # 处理父目录
                current = current.parent if current.parent is not None else current
                continue
                
            # 检查目录是否已存在
            found = False
            for child in current.children:
                if child.name == part:
                    current = child
                    found = True
                    break
            
            # 如果不存在则创建新目录
            if not found:
                new_dir = DirNode(name=part, parent=current)
                current.children.append(new_dir)
                current = new_dir
                print(f"已创建目录: {part}")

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

    def _find_dir(self, path: str) -> Optional[DirNode]:
        """辅助方法：根据路径查找目录节点"""
        # 确定起始目录
        if path.startswith("/"):
            current = self.root
        else:
            current = self.current_dir

        # 分割路径并过滤空值和"."
        path_parts = [p for p in path.split("/") if p not in ("", ".")]

        # 逐级查找目录
        for part in path_parts:
            if part == "..":
                # 处理父目录
                current = current.parent if current.parent is not None else current
                continue
                
            # 查找子目录
            found = False
            for child in current.children:
                if child.name == part:
                    current = child
                    found = True
                    break
            
            if not found:
                return None
                
        return current

    def rmdir(self, path: str) -> None:
        """删除目录（支持空目录和非空目录的递归删除）"""
        # 查找目标目录
        target_dir = self._find_dir(path)
        
        if not target_dir:
            print(f"目录 {path} 不存在")
            return
            
        # 防止删除根目录
        if target_dir == self.root:
            print("不允许删除根目录")
            return
            
        # 获取父目录
        parent_dir = target_dir.parent
        if not parent_dir:
            print("无法删除根目录")
            return
            
        # 递归删除所有子目录
        def _delete_children(node: DirNode):
            for child in node.children[:]:  # 使用切片创建副本，避免迭代中修改列表
                _delete_children(child)
                node.children.remove(child)
                print(f"已删除目录: {child.name}")
        
        # 删除目标目录的所有子目录
        _delete_children(target_dir)
        
        # 从父目录中删除目标目录
        parent_dir.children.remove(target_dir)
        print(f"已删除目录: {target_dir.name}")


# 测试代码
if __name__ == "__main__":
    fs = SimpleFileSystem()
    print("初始当前路径:", fs.pwd())  # 应输出 /
    
    # 测试递归创建目录
    print("\n===== 测试递归创建目录 =====")
    fs.mkdir_p("a/b/c")
    fs.mkdir_p("/home/user/docs")
    fs.cd("home")
    print("当前路径:", fs.pwd())  # 应输出 /home
    fs.mkdir_p("../etc/config")
    print("etc目录内容:", fs.ls())  # 应输出 ['user'] （当前在home目录）
    
    # 测试目录删除
    print("\n===== 测试目录删除 =====")
    fs.cd("/")
    print("根目录内容:", fs.ls())  # 应输出 ['a', 'home', 'etc']
    fs.rmdir("a/b")
    print("a目录内容:", fs.ls())  # 应输出 []
    fs.rmdir("home")
    print("根目录内容:", fs.ls())  # 应输出 ['a', 'etc']
    fs.rmdir("nonexistent")  # 应提示 目录 nonexistent 不存在
    fs.rmdir("/")  # 应提示 不允许删除根目录