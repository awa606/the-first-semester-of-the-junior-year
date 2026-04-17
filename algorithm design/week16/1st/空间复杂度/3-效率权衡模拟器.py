# -*- coding: utf-8 -*-
"""
Created on Mon Dec 22 11:56:36 2025

@author: Administrator
"""

import time

class EfficiencyTradeoff:
    """
    效率权衡模拟器
    展示如何通过占用额外内存（字典/索引）来极速提升查询性能。
    """
    
    def __init__(self, data_list):
        self.data = data_list
        # 预处理：建立一个索引（这会额外占用 O(N) 的空间）
        self.index = {val: True for val in data_list}

    def slow_search(self, target):
        """
        方案 A：空间 O(1)，时间 O(N)
        逻辑：直接遍历列表。不需要额外内存，但很慢。
        """
        start = time.time()
        found = False
        for item in self.data:
            if item == target:
                found = True
                break
        return time.time() - start

    def fast_search(self, target):
        """
        方案 B：空间 O(N)，时间 O(1)
        逻辑：使用预先建立的索引。占用了内存，但瞬间完成。
        """
        start = time.time()
        found = target in self.index
        return time.time() - start

# --- 课堂互动演示 ---
if __name__ == "__main__":
    # 模拟 100 万个已读 ID
    user_history = [f"id_{i}" for i in range(1000000)]
    lab = EfficiencyTradeoff(user_history)
    
    target = "id_999999"
    
    # 对比耗时
    time_slow = lab.slow_search(target)
    time_fast = lab.fast_search(target)
    
    print(f"数据量: 1,000,000 条")
    print(f"方案 A (省内存，O(1) 空间): 耗时 {time_slow:.6f} 秒")
    print(f"方案 B (费内存，O(N) 空间): 耗时 {time_fast:.6f} 秒")
    print(f"结论：方案 B 用内存换取了约 {int(time_slow/max(time_fast, 1e-9))} 倍的速度提升！")
