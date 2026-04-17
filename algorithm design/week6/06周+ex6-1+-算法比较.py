# -*- coding: utf-8 -*-
"""
Created on Mon Oct 27 16:57:35 2025

@author: Administrator
"""

import time

# 算法1-1: 朴素递归
def fibonacci_recursive(n):
    """
    使用简单的递归方法计算斐波那契数。
    """
    if n <= 1:
        return n
    return fibonacci_recursive(n - 1) + fibonacci_recursive(n - 2)

# 算法1-2: DP优化
class FibonacciDP:
    def __init__(self):
        self.memo = {}  # 初始化备忘录

    def calculate(self, n):
        # 检查备忘录
        if n in self.memo:
            return self.memo[n]
        # 处理初始条件
        if n <= 1:
            return n
        # 递归计算并存储结果
        result = self.calculate(n - 1) + self.calculate(n - 2)
        self.memo[n] = result
        return result

    def clear_memo(self):
        """清空备忘录"""
        self.memo = {}

# 测试性能的函数
def test_performance(n):
    # 测试递归版本
    start_rec = time.time()
    fib_rec = fibonacci_recursive(n)
    end_rec = time.time()
    time_rec = end_rec - start_rec
    
    # 测试DP版本
    fib_dp_obj = FibonacciDP()
    start_dp = time.time()
    fib_dp = fib_dp_obj.calculate(n)
    end_dp = time.time()
    time_dp = end_dp - start_dp
    
    print(f"For n={n}:")
    print(f"  Recursive: Result = {fib_rec}, Time = {time_rec:.6f} seconds")
    print(f"  DP: Result = {fib_dp}, Time = {time_dp:.6f} seconds")
    print("---")

# --- 测试代码 ---
if __name__ == "__main__":
    test_performance(10)
    test_performance(20)
    test_performance(30)
    # test_performance(50)
    
    # 对于更大n，如50，递归会超时或栈溢出，但DP快且不会溢出
    fib_dp_obj = FibonacciDP(50)
    start_large = time.time()
    fib_50 = fib_dp_obj.calculate(50)
    end_large = time.time()
    print(f"For n=50 (DP only): Result = {fib_50}, Time = {end_large - start_large:.6f} seconds")