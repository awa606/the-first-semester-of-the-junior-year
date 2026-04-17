# -*- coding: utf-8 -*-
"""
Created on Fri Oct 31 08:12:01 2025

@author: Administrator
"""

"""
斐波那契分析器：演示自顶向下DP vs 自底向上DP的区别
Created on Thu Oct 30 22:19:27 2025
@author: harold
"""

import time
from typing import Dict

class FibonacciAnalyzer:
    _call_counter = 0
    _max_depth = 0
    _memo: Dict[int, int] = {}

    @staticmethod
    def recursive_fib(n: int, stepwise: bool = False) -> int:
        """朴素递归（无DP优化）"""
        if n < 0:
            raise ValueError("n必须是非负整数")
        FibonacciAnalyzer._call_counter += 1
        current_depth = 1
        if stepwise:
            indent = "  " * current_depth
            print(f"{indent}→ 进入 fib({n}) (调用#{FibonacciAnalyzer._call_counter}, 深度{current_depth})")
            time.sleep(0.15)
        if n <= 1:
            if stepwise:
                print(f"{indent}  基例: fib({n}) 返回 {n}")
                time.sleep(0.15)
            return n
        if stepwise:
            print(f"{indent}  分支: 调用 fib({n-1}) 和 fib({n-2})...")
            time.sleep(0.15)
        left = FibonacciAnalyzer.recursive_fib(n - 1, stepwise)
        right = FibonacciAnalyzer.recursive_fib(n - 2, stepwise)
        result = left + right
        if stepwise:
            print(f"{indent}← 返回: fib({n-1})={left} + fib({n-2})={right} = {result}")
            FibonacciAnalyzer._max_depth = max(FibonacciAnalyzer._max_depth, current_depth)
            time.sleep(0.15)
        return result

    @staticmethod
    def memoized_fib(n: int, verbose: bool = False) -> int:
        """
        自顶向下DP（备忘录法）：从fib(n)递归向下，按需计算并缓存
        """
        memo = {}
        call_order = []  # 记录计算顺序
        
        def fib(k: int):
            if k in memo:
                if verbose:
                    print(f"  缓存命中: fib({k}) = {memo[k]}")
                return memo[k]
            
            call_order.append(k)  # 记录调用顺序
            
            if k <= 1:
                memo[k] = k
                if verbose:
                    print(f"  基例: fib({k}) = {k}")
                return k
            
            if verbose:
                print(f"  计算: fib({k}) = fib({k-1}) + fib({k-2})")
            
            memo[k] = fib(k-1) + fib(k-2)
            
            if verbose:
                print(f"  状态转移：memo[{k}] = {memo[k-1]} + {memo[k-2]} = {memo[k]}")
            return memo[k]
        
        print("\n=== 自顶向下DP（备忘录法）===")
        print("特点：从fib(n)递归向下分解，按需计算并缓存\n")
        
        result = fib(n)
        
        print(f"\n计算顺序（自顶向下）: {call_order}")
        print("\n备忘录DP表格：")
        print("索引   数值")
        for i in range(n+1):
            print(f" {i:<5} {memo.get(i, '-')}")
        return result

    @staticmethod
    def bottom_up_fib(n: int, verbose: bool = False) -> int:
        """
        自底向上DP（表格法）：从fib(0)迭代向上，逐步填表
        """
        if n < 0:
            raise ValueError("n必须是非负整数")
        
        print("\n=== 自底向上DP（表格法）===")
        print("特点：从fib(0)开始迭代，逐步填充到fib(n)\n")
        
        dp = [0] * (max(2, n+1))
        dp[0], dp[1] = 0, 1
        
        fill_order = [0, 1]  # 记录填表顺序
        
        if verbose:
            print("填表过程：")
            print(f"  初始化: dp[0]=0, dp[1]=1")
        
        for i in range(2, n + 1):
            dp[i] = dp[i-1] + dp[i-2]
            fill_order.append(i)
            if verbose:
                print(f"  状态转移：dp[{i}] = dp[{i-1}] + dp[{i-2}] = {dp[i-1]} + {dp[i-2]} = {dp[i]}")
        
        print(f"\n填表顺序（自底向上）: {fill_order}")
        print("\nDP表格：")
        print("索引   数值")
        for i in range(n+1):
            print(f" {i:<5} {dp[i]}")
        return dp[n]

    @staticmethod
    def reset_counters():
        FibonacciAnalyzer._call_counter = 0
        FibonacciAnalyzer._max_depth = 0
        FibonacciAnalyzer._memo.clear()

if __name__ == "__main__":
    print("=" * 60)
    print("斐波那契分析器：递归 vs DP优化")
    print("=" * 60)
    print("方法说明:")
    print("  1 = 朴素递归（无DP优化，O(2^n)）")
    print("  2 = 自顶向下DP（备忘录法，递归+缓存）")
    print("  3 = 自底向上DP（表格法，迭代填表）")
    print("=" * 60)
    
    while True:
        try:
            user_input = input("\n输入整数 n (q退出): ").strip().lower()
            if user_input in ['q', 'quit']:
                print("再见！")
                break
            n = int(user_input)
            if n < 0:
                print("错误: n必须>=0")
                continue
            
            method = input("选择方法 (1/2/3, 默认2): ").strip() or '2'
            FibonacciAnalyzer.reset_counters()
            start_time = time.time()
            
            if method == '1':
                stepwise = input("步进演示? (y/n): ").strip().lower() == 'y'
                result = FibonacciAnalyzer.recursive_fib(n, stepwise)
                print(f"\n总调用次数: {FibonacciAnalyzer._call_counter}")
            elif method == '2':
                result = FibonacciAnalyzer.memoized_fib(n, verbose=True)
            elif method == '3':
                result = FibonacciAnalyzer.bottom_up_fib(n, verbose=True)
            else:
                print("错误: 请选择 1/2/3")
                continue
            
            end_time = time.time()
            print(f"\n{'='*60}")
            print(f"结果: fib({n}) = {result}")
            print(f"耗时: {end_time - start_time:.4f}秒")
            print(f"{'='*60}")
            
        except ValueError:
            print("错误: 请输入有效整数")
        except KeyboardInterrupt:
            print("\n\n用户中断，退出程序。")
            break
