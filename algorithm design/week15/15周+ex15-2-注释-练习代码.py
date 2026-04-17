# -*- coding: utf-8 -*-
"""
Created on Thu Dec 18 09:19:06 2025

@author: Administrator
"""

from typing import Optional, Dict, List, Tuple


class TrieNode:
    """
    TrieNode（字典树节点）

    重点理解：
    1) 节点本身不保存“完整单词”，只保存：
       - children：从当前节点出发，下一步能走哪些字符（边）
       - isEnd：走到这个节点时，是否恰好构成了一个完整单词

    2) 一个单词 word = '你好世界'
       插入后，其实是在树中形成一条路径：
       ROOT -> '你' -> '好' -> '世' -> '界'
       并把最后一个节点的 isEnd = True（插旗）
    """
    def __init__(self):
        # children 是一张“路标表”：key=字符, value=下一个 TrieNode
        # 例如：node.children['你'] = TrieNode()
        self.children: Dict[str, "TrieNode"] = {}

        # isEnd=True 表示：从 ROOT 走到这里的路径，构成一个“完整单词”
        # 例如插入了 "你好世界"，那么走到 '界' 节点时 isEnd=True
        # 但走到 '好' 节点时 isEnd=False（除非你也插入了 "你好"）
        self.isEnd: bool = False


class Trie:
    """
    Trie（前缀树/字典树）

    这份代码实现了 5 个核心能力：
    1) insert(word)       ：插入单词
    2) search(word)       ：判断单词是否存在（必须走通路径 AND 终点 isEnd=True）
    3) startsWith(prefix) ：判断前缀是否存在（只要求路径走通，不要求 isEnd=True）
    4) delete(word)       ：删除单词（回溯清理“无用节点”）
    5) autoComplete(prefix)：前缀补全（找到前缀节点后 DFS 收集所有完整单词）

    教学要点：
    - Trie 的 “精髓 ”就是：查找复杂度取决于单词长度 L，而不是词库大小 N。
    - 最容易写错的是 delete：要避免误删共享前缀（被其它单词使用的节点）。
    """
    def __init__(self):
        # root 节点表示“空字符串”，是所有路径的起点
        self.root = TrieNode()

    # ---------------------------
    # 1) 插入 insert
    # ---------------------------
    def insert(self, word: str) -> None:
        """
        把 word 插入 Trie。

        步骤：
        1) 从 root 出发
        2) 遍历 word 的每个字符 char
           - 如果当前节点没有 char 这条路，就创建新节点
           - 沿着 char 这条路走到子节点
        3) 遍历结束，在终点插旗：isEnd=True

        例：插入 "你好世界"
        ROOT
         └─你
            └─好
               └─世
                  └─界(End)
        """
        node = self.root
        for char in word:
            # 如果不存在这条边，就新建节点（修路）
            if char not in node.children:
                node.children[char] = TrieNode()
            # 指针下移：走到下一个节点
            node = node.children[char]

        # 插旗：表示这个路径对应的字符串是一个完整单词
        node.isEnd = True

    # ---------------------------
    # 2) 删除 delete（最难）
    # ---------------------------
    def delete(self, word: str) -> bool:
        """
        删除单词 word。

        核心难点：
        - Trie 中很多单词共享前缀，例如：
          "你好世界" 和 "你好天才" 共用 "你"->"好"
        - 删除 "你好世界" 时，不能把 "你"->"好" 删除，否则会破坏 "你好天才"

        解决方法：用栈记录路径，然后从后往前回溯清理：
        - 先把终点 isEnd 取消（拔旗）
        - 再回退检查：某个子节点如果
            (1) children 为空（没有后续分支）
            (2) isEnd=False（不是其它单词的终点）
          那么它就是“孤儿节点”，可以安全删除
        - 一旦遇到“还有分支”或“是其它单词终点”的节点，立刻停止
        """
        node = self.root

        # stack 记录“走过的边”，用于回溯：
        # 每个元素是 (parent_node, char)
        # 表示从 parent_node 沿 char 走到了 child
        stack: List[Tuple[TrieNode, str]] = []

        # 1) 沿着 word 的路径向下走，同时记录路径
        for char in word:
            if char not in node.children:
                return False  # 路径断了：说明单词根本不存在
            stack.append((node, char))
            node = node.children[char]

        # 2) 路径存在，但如果终点没插旗，说明 word 只是前缀，不是完整单词
        if not node.isEnd:
            return False

        # 3) 拔旗：先把该单词“从字典里移除”
        node.isEnd = False

        # 4) 回溯删除无用节点
        while stack:
            parent, char = stack.pop()
            child = parent.children[char]

            # 条件：child 没有子分支且不是任何单词的终点
            # 说明没有任何单词再需要它，可以删
            if (not child.children) and (not child.isEnd):
                del parent.children[char]
            else:
                # 一旦 child 还有分支，或 child 是其他单词的结尾
                # 说明这个节点仍然有用（被其它单词共享），不能再往上删
                break

        return True

    # ---------------------------
    # 3) 查询 search
    # ---------------------------
    def search(self, word: str) -> bool:
        """
        判断 word 是否存在于 Trie。

        判定规则（非常重要）：
        - 路径必须能走通
        - 并且终点节点 isEnd=True（表示曾插入过完整单词）

        例：
        插入了 "你好世界"，没有插入 "你好"
        - search("你好") => False（路径走通，但 isEnd=False）
        - search("你好世界") => True
        """
        node = self.root
        for char in word:
            if char not in node.children:
                return False  # 路断了
            node = node.children[char]
        return node.isEnd  # 终点是否插旗

    # ---------------------------
    # 4) 前缀判断 startsWith
    # ---------------------------
    def startsWith(self, prefix: str) -> bool:
        """
        判断是否存在某个单词以 prefix 开头。

        判定规则：
        - 只要求 prefix 的路径能走通
        - 不要求终点 isEnd=True

        例：
        插入了 "你好世界"，
        startsWith("你好") => True
        """
        node = self.root
        for char in prefix:
            if char not in node.children:
                return False
            node = node.children[char]
        return True

    # ---------------------------
    # 5) 找到前缀节点 startsWithNode（给自动补全用）
    # ---------------------------
    def startsWithNode(self, prefix: str) -> Optional[TrieNode]:
        """
        返回 prefix 对应的节点（如果不存在返回 None）。

        为什么要返回节点？
        因为自动补全的关键思路是：
        1) 先走到 prefix 的末尾节点
        2) 再从这个节点向下 DFS，把所有 isEnd=True 的路径收集起来
        """
        node = self.root
        for char in prefix:
            if char not in node.children:
                return None
            node = node.children[char]
        return node

    # ---------------------------
    # 6) 自动补全 autoComplete（Trie 最经典的应用）
    # ---------------------------
    def autoComplete(self, prefix: str, limit: int = 10) -> list:
        """
        自动补全：返回最多 limit 个以 prefix 开头的单词。

        核心流程：
        1) 找到 prefix 的节点 start_node
        2) 从 start_node 开始 DFS
        3) 每当遇到 isEnd=True，就把当前路径作为一个候选结果

        注意：
        - 这里使用 DFS，因此返回结果顺序受 children 的遍历顺序影响
          （若希望固定字典序，可对 current.children.items() 排序）
        """
        node = self.startsWithNode(prefix)
        if not node:
            return []

        result: List[str] = []

        def dfs(current: TrieNode, path: List[str]) -> None:
            """
            current：当前 DFS 走到的节点
            path：从 root 到当前的字符序列（这里传的是字符列表，最后 join 成字符串）
            """
            # 如果到达的节点是单词终点，则收集一个完整候选
            if current.isEnd:
                result.append("".join(path))

                # 小优化：如果已达到 limit，可以提前返回
                if len(result) >= limit:
                    return

            # 继续向下遍历所有分支
            for ch, child in current.children.items():
                if len(result) >= limit:
                    return
                dfs(child, path + [ch])

        dfs(node, list(prefix))
        return result[:limit]

    # ---------------------------
    # 7) 显示 Trie（教学辅助）
    # ---------------------------
    def display(self) -> None:
        """
        打印整棵树（简易版）。

        marker='✓' 表示该节点 isEnd=True，即这里是一个单词终点。
        """
        print("=========树结构=========")
        self._display(self.root, indent="")

    def _display(self, node: TrieNode, indent: str) -> None:
        """
        递归打印子树
        indent：控制缩进，实现“树形层级”展示
        """
        for key, child in node.children.items():
            marker = "✓" if child.isEnd else ""
            print(f"{indent}|-- {key} {marker}")
            self._display(child, indent + "    ")


# =================


# 测试代码
obj = Trie()
obj.insert("你好世界")
obj.insert("你好世界很美")
obj.insert("你好天才")
obj.insert("你好疯子")
obj.insert("我很好")

print(obj.search("你好"))  # False
print(obj.search("你好世界"))  # True
print(obj.startsWith("我"))  # True
print(obj.autoComplete("你好世界"))  # ['你好世界', '你好世界很美']
print(obj.autoComplete("你好"))  # ['你好世界', '你好世界很美', '你好天才', '你好疯子']
print(obj.autoComplete("不好"))  # []
obj.display()
obj.delete("你好疯子")
obj.display()