"""
    任务13-1: 搜索标签补全提示
"""

from dataManager import *
import pathlib


# =============================================================================
# 
# TrieNode是前缀树中的基础节点结构。每个节点包含一个 children 字典，
# 用于存储以当前节点为前缀的所有子字符节点（字符作为键，对应的 TrieNode 实例作为值）。
# 此外，还有一个布尔值 isEnd，表示该节点是否为某个完整单词的结束节点。
# 这种设计允许我们在插入或查找时灵活扩展字符路径，并且标识哪些路径代表了一个完整的词语。
# 
# 
# =============================================================================


class TrieNode:
    def __init__(self):
        self.children = {}
        self.isEnd = False


# =============================================================================
# 
# Trie.__init__() 构造函数：Trie 类代表整个前缀树的数据结构。
# 
# 它通过一个 root 属性来维护树的根节点。
# 
# 构造函数中通过创建一个 TrieNode() 实例初始化根节点。
# 
# 这个根节点不存储具体字符，但它是所有词汇路径的起点。
# 
# =============================================================================


class Trie:
    def __init__(self):
        self.root = TrieNode()
        
# =============================================================================
#         
#   Trie.insert(word) 方法：insert 方法用于向前缀树中插入一个词。
#   它从根节点开始，逐个读取字符串中的字符，并沿着树结构向下推进。
#   如果某个字符在当前节点的 children 中不存在，就创建一个新的 TrieNode() 并加入对应的字典中。
#   遍历完所有字符后，最后一个节点被标记为 isEnd=True，表示这个路径代表了一个完整的词。
#         
# =============================================================================
        

    def insert(self, word: str):
        node = self.root
        for ch in word:
            if ch not in node.children:
                node.children[ch] = TrieNode()
            node = node.children[ch]
        node.isEnd = True


# =============================================================================
# Trie.startsWith(prefix) 方法：startsWith 方法用于判断是否存在以给定前缀开头的词。
# 它与 search 相似，也是依次查找前缀中的每个字符。
# 如果所有字符都能找到，说明树中存在某些词以该前缀开始，返回 True。
# 与 search 不同的是，它不关心路径是否形成一个完整的词。
# 
# =============================================================================


    def startsWith(self, prefix: str):
        node = self.root
        for ch in prefix:
            if ch not in node.children:
                return None
            node = node.children[ch]
        return node
    
    
    

    def autoComplete(self, prefix: str, limit=10):
        node = self.startsWith(prefix)
        if not node:
            return []

        result = []

        def dfs(current, path):
            if current.isEnd:
                result.append("".join(path))
            for ch, child in current.children.items():
                dfs(child, path + [ch])

        dfs(node, list(prefix))
        return result[:limit]  # 最多返回 limit 个结果


def main():
    curdir = pathlib.Path(__file__).parent
    datafile = curdir / 'data.csv'
    loadData = LoadData(datafile)

    trie = Trie()

    # 加载后插入所有标签
    for video in loadData.videoManager.videos.values():
        for tag in video.tags:
            trie.insert(tag)

    for _ in range(5):
        prefix = input("请输入标签前缀: ").lower()
        suggestions = trie.autoComplete(prefix, limit=6)
        print("自动补全建议: ", suggestions)


if __name__ == '__main__':
    main()
