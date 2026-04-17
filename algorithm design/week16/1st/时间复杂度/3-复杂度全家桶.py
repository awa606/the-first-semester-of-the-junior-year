# -*- coding: utf-8 -*-
"""
Created on Mon Dec 22 10:59:43 2025

@author: Administrator
"""

import math

class ComplexityDemonstrator:
    """
    复杂度全家桶：展示不同算法等级的代码特征
    """
    
    def __init__(self, data_list):
        self.data = data_list
        self.n = len(data_list)

    def constant_o1(self):
        """
        O(1) - 常数级：上帝视角
        特征：没有循环，直接通过索引取值
        """
        return self.data[0] if self.n > 0 else None

    def logarithmic_ologn(self, target):
        """
        O(log n) - 对数级：折半英雄 (二分查找)
        特征：每次循环数据量减半 (while n > 0: n /= 2)
        """
        low, high = 0, self.n - 1
        steps = 0
        while low <= high:
            steps += 1
            mid = (low + high) // 2
            if self.data[mid] == target:
                return f"找到目标，花费步数: {steps}"
            elif self.data[mid] < target:
                low = mid + 1
            else:
                high = mid - 1
        return f"未找到，花费步数: {steps}"

    def linear_on(self):
        """
        O(n) - 线性级：老实人
        特征：单层循环，从头走到尾
        """
        count = 0
        for item in self.data:
            count += 1
        return f"扫描完成，步数: {count}"

    def quadratic_on2(self):
        """
        O(n^2) - 平方级：噩梦
        特征：嵌套循环，每个人都要和所有人打交道
        """
        steps = 0
        # 注意：我们只模拟小规模的 n2
        limit = min(self.n, 100) # 防止课堂演示卡死
        for i in range(limit):
            for j in range(limit):
                steps += 1
        return f"嵌套扫描(前100项)，步数: {steps}"

# --- 课堂互动 ---
if __name__ == "__main__":
    test_data = list(range(1000000)) # 100万个有序数据
    demo = ComplexityDemonstrator(test_data)

    print(f"--- 数据规模 N = 1,000,000 ---")
    print(f"1. {demo.constant_o1()} -> [O(1) 无论数据多大，1步完成]")
    print(f"2. {demo.logarithmic_ologn(999999)} -> [O(log N) 100万数据只要 20 步!]")
    print(f"3. {demo.linear_on()} -> [O(N) 100万数据要走 100万步]")
    print(f"4. 如果运行 O(N^2)，100万数据要走 1万亿步... 我们不敢跑。")
