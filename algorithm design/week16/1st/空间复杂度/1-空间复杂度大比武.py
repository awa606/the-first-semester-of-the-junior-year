# -*- coding: utf-8 -*-
"""
Created on Mon Dec 22 11:14:58 2025

@author: Administrator
"""

import sys

class MemoryShowdown:
    """
    空间复杂度大比武：展示 O(N) 和 O(1) 的内存占用差异
    """

    def luxurious_sum(self, n):
        """
        方案 A：空间 O(N)
        逻辑：先创建一个包含 N 个元素的列表，再求和
        """
        print(f"--- 方案 A (O(N)) 开始执行 (N={n}) ---")
        try:
            data = [i for i in range(n)]  # 这里的内存占用随 N 线性增长
            total = sum(data)
            # 测量这个列表占了多少字节
            size_mb = sys.getsizeof(data) / (1024 * 1024)
            print(f"成功！列表占用内存: {size_mb:.2f} MB")
            return total
        except MemoryError:
            print("💥 内存炸了！(Memory Error)")

    def thrifty_sum(self, n):
        """
        方案 B：空间 O(1)
        逻辑：只用一个变量记录总和
        """
        print(f"--- 方案 B (O(1)) 开始执行 (N={n}) ---")
        total = 0
        for i in range(n):
            total += i  # 无论 N 多大，始终只用这一个变量
        print(f"成功！额外占用内存: 忽略不计 (仅几个字节)")
        return total

if __name__ == "__main__":
    lab = MemoryShowdown()
    
    # 1. 小规模测试
    lab.luxurious_sum(100000)
    lab.thrifty_sum(100000)
    
    # 2. 大规模测试：让学生猜猜看会发生什么
    print("\n>>> 挑战 1 亿个数据！")
    # 警告：以下操作可能导致电脑短暂卡顿
    lab.luxurious_sum(100000000) 
    lab.thrifty_sum(100000000)
