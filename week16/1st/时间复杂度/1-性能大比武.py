# -*- coding: utf-8 -*-
"""
Created on Sun Dec 21 13:28:33 2025

@author: Administrator
"""

import time
import random

class PerformanceShowdown:
    """
    性能大比武：对比 O(N^2) 和 O(N) 的真实运行速度
    """
    
    def __init__(self, data_size=10000):
        # 准备数据：生成一万个随机数
        self.data_size = data_size
        self.numbers = [random.randint(1, 10000) for _ in range(data_size)]
        self.target = 9999  # 寻找相加等于这个数的两个数
        print(f"--- 实验准备：生成了 {data_size} 条数据 ---")

    def brute_force_method(self):
        """
        方案 A：暴力解法 (O(N^2))
        逻辑：每拿到一个数，都去和剩下的所有人比对一遍。
        """
        start_time = time.time()
        found = False
        
        # 双重循环：像极了强迫症，每一步都要重看一遍
        for i in range(len(self.numbers)):
            for j in range(i + 1, len(self.numbers)):
                if self.numbers[i] + self.numbers[j] == self.target:
                    found = True
                    break
            if found: break
            
        end_time = time.time()
        print(f"【方案 A (暴力法)】耗时: {end_time - start_time:.4f} 秒")

    def optimized_method(self):
        """
        方案 B：聪明办法 (O(N))
        逻辑：利用“记账本”（哈希表），看一眼就记住谁来过。
        """
        start_time = time.time()
        seen = set() # 这是一个神奇的“记账本”
        found = False
        
        # 只走一遍：像极了高手，过目不忘
        for num in self.numbers:
            needed = self.target - num
            if needed in seen:
                found = True
                break
            seen.add(num)
            
        end_time = time.time()
        print(f"【方案 B (优化法)】耗时: {end_time - start_time:.4f} 秒")

# --- 课堂演示脚本 ---
if __name__ == "__main__":
    # 场景 1：数据量较小时 (1,000条)
    print("\n>>> 场景 1：数据量 1,000 条（我们觉得：没区别嘛）")
    lab_small = PerformanceShowdown(data_size=1000)
    lab_small.brute_force_method()
    lab_small.optimized_method()

    # 场景 2：数据量增大 (15,000条)
    print("\n>>> 场景 2：数据量 15,000 条（差距开始显现...）")
    lab_large = PerformanceShowdown(data_size=15000)
    lab_large.brute_force_method()
    lab_large.optimized_method()
    
    # 场景 3：数据量进一步增大 (30,000条)
    print("\n>>> 场景 3：数据量 300,000 条（暴力法开始“怀疑人生”）")
    lab_huge = PerformanceShowdown(data_size=300000)
    lab_huge.brute_force_method()
    lab_huge.optimized_method()
