# -*- coding: utf-8 -*-
"""
Created on Sun Dec 14 22:10:08 2025

@author: Administrator
"""

import time
import os
from typing import Dict, Optional, List


class TrieNode:
    def __init__(self):
        self.children: Dict[str, "TrieNode"] = {}
        self.isEnd: bool = False


class Trie:
    def __init__(self, step_delay: float = 0.5, clear_each_step: bool = False):
        self.root = TrieNode()
        self.step_delay = step_delay
        self.clear_each_step = clear_each_step

    # ========== 基础功能 ==========
    def insert(self, word: str) -> None:
        node = self.root
        for char in word:
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]
        node.isEnd = True

    def search(self, word: str) -> bool:
        node = self._find_node(word)
        return bool(node and node.isEnd)

    def startsWith(self, prefix: str) -> bool:
        return self._find_node(prefix) is not None

    def _find_node(self, text: str) -> Optional[TrieNode]:
        node = self.root
        for char in text:
            if char not in node.children:
                return None
            node = node.children[char]
        return node

    # ========== 打印整棵树（字符在边上） ==========
    def print_ascii_tree_edges(self) -> None:
        """
        目标：把字符显示在“边”上，而不是“节点”上。
        节点只显示形状：○ 普通节点，●[END] 终止节点
        """
        print("\n" + "=" * 70)
        print("📌 Trie 全貌（字符在边上 Edge-labeled）")
        print("说明：节点=路口(○/●)，字符=边标签 (x)；路径上的边标签串起来才是字符串 [web:87][web:161]")
        print("=" * 70)

        root_mark = "●[END]" if self.root.isEnd else "○"
        print(f"{root_mark} ROOT(空字符串)")

        keys = sorted(self.root.children.keys())
        for idx, edge_char in enumerate(keys):
            is_last = (idx == len(keys) - 1)
            child = self.root.children[edge_char]
            self._print_subtree_edges(child, edge_char=edge_char, prefix="", is_last=is_last)

        print("=" * 70 + "\n")

    def _print_subtree_edges(self, node: TrieNode, edge_char: str, prefix: str, is_last: bool) -> None:
        """
        edge_char: 父 -> 当前节点 的边标签
        prefix:    上一层缩进
        """
        branch = "└──" if is_last else "├──"
        node_mark = "●[END]" if node.isEnd else "○"

        # 关键：字符写在边上，而不是节点上
        # 画法：branch-(字)-> node
        print(f"{prefix}{branch}─({edge_char})─> {node_mark}")

        next_prefix = prefix + ("    " if is_last else "│   ")
        child_keys = sorted(node.children.keys())
        for idx, next_edge_char in enumerate(child_keys):
            child_is_last = (idx == len(child_keys) - 1)
            self._print_subtree_edges(
                node.children[next_edge_char],
                edge_char=next_edge_char,
                prefix=next_prefix,
                is_last=child_is_last
            )

    # ========== 每一步画路径（字符也放在边上） ==========
    def trace_walk_edges(self, text: str) -> None:
        """
        每一步画“路径链”，同样把字符画在边上。
        """
        node = self.root
        walked: List[str] = []

        for step, char in enumerate(text, start=1):
            self._maybe_clear()
            print(f"🎯 目标输入：'{text}'")
            print(f"🔹 第 {step} 步：准备走字符 '{char}'（走一条边）")
            print(f"   已走路径：'{''.join(walked)}'")
            print(f"   当前可走边：{sorted(node.children.keys()) if node.children else []}\n")
            self._draw_path_edges(walked, note="(当前指针：尚未走本步)")
            time.sleep(self.step_delay)

            if char not in node.children:
                self._maybe_clear()
                print(f"🎯 目标输入：'{text}'")
                print(f"❌ 第 {step} 步失败：没有边标签 '{char}'\n")
                self._draw_path_edges(walked + [f"{char}✗"], note="(断边：不存在)")
                return

            node = node.children[char]
            walked.append(char)

            self._maybe_clear()
            print(f"🎯 目标输入：'{text}'")
            print(f"✅ 第 {step} 步成功：沿边 '{char}' 到达下一节点\n")
            self._draw_path_edges(walked, note="(当前指针：已完成本步)")
            time.sleep(self.step_delay)

        self._maybe_clear()
        print(f"🎯 目标输入：'{text}'")
        print("🏁 路径走完，检查终点是否是词（isEnd）...\n")
        self._draw_path_edges(walked, note=f"(终点：isEnd={node.isEnd})")
        print(f"\nsearch('{text}') => {node.isEnd}")

    def _draw_path_edges(self, path_chars: List[str], note: str = "") -> None:
        """
        只画 ROOT 到当前的“链”，并把字符放在边上：
        ○ ROOT
        └─(你)─> ○
            └─(好)─> ●[END]
        """
        print("Trie 路径链（字符在边上）：")
        print("○ ROOT(空)")
        if not path_chars:
            print(f"└─( )─> [指针仍在 ROOT] {note}")
            return

        # 从 root 出发，逐步定位节点，用于标 END
        prefix_str = ""
        for i, edge in enumerate(path_chars):
            indent = "    " * i

            if "✗" in str(edge):
                # 断边直接画出来，不再查节点
                print(f"{indent}└─({edge})─> ✗  <-- {note if i == len(path_chars)-1 else ''}")
                continue

            prefix_str += edge
            n = self._find_node(prefix_str)
            node_mark = "●[END]" if (n and n.isEnd) else "○"
            tail = f"  <-- {note}" if i == len(path_chars) - 1 and note else ""
            print(f"{indent}└─({edge})─> {node_mark}{tail}")

    def _maybe_clear(self) -> None:
        if not self.clear_each_step:
            return
        os.system("cls" if os.name == "nt" else "clear")


# ========== 课堂演示入口 ==========
if __name__ == "__main__":
    trie = Trie(step_delay=0.6, clear_each_step=False)

    # 先按你的 insert 建树
    trie.insert("你好世界")
    trie.insert("你好世界很美")
    trie.insert("你好天才")
    trie.insert("你好疯子")
    trie.insert("我很好")

    # 1) 先显示整棵树（字符在边上）
    trie.print_ascii_tree_edges()

    # 2) 再逐步演示路径（字符同样在边上）
    
    trie.trace_walk_edges("你好")
    # trie.trace_walk_edges("你好世界")
    # trie.trace_walk_edges("你坏")
