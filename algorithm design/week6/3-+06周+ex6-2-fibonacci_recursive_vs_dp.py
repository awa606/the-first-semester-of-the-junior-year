#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu Oct 30 22:19:27 2025

@author: harold
"""

import time
from typing import Dict, Optional, List

class FibonacciAnalyzer:
    _call_counter = 0
    _max_depth = 0
    _memo: Dict[int, int] = {}

    @staticmethod
    def recursive_fib(n: int, stepwise: bool = False) -> int:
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
        # 备忘录字典，自动记录每一步
        memo = {}
        def fib(k: int):
            if k in memo:
                return memo[k]
            if k <= 1:
                memo[k] = k
                return k
            memo[k] = fib(k-1) + fib(k-2)
            if verbose:
                print(f"状态转移：memo[{k}] = {memo[k-1]} + {memo[k-2]} = {memo[k]}")
            return memo[k]
        result = fib(n)
        # 打印表格
        print("\n备忘录DP表格：")
        print("索引   数值")
        for i in range(n+1):
            print(f" {i:<5} {memo.get(i, '-')}")
        return result

    @staticmethod
    def bottom_up_fib(n: int, verbose: bool = False) -> int:
        if n < 0:
            raise ValueError("n必须是非负整数")
        dp = [0] * (max(2, n+1))
        dp[0], dp[1] = 0, 1
        if verbose:
            print("\n自底向上DP填表过程：")
        for i in range(2, n + 1):
            dp[i] = dp[i-1] + dp[i-2]
            if verbose:
                print(f"状态转移：dp[{i}] = dp[{i-1}] + dp[{i-2}] = {dp[i-1]} + {dp[i-2]} = {dp[i]}")
        # 打印表格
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
    print("=== 斐波那契分析器：递归 vs DP优化 ===")
    print("方法: 1=朴素递归, 2=备忘录DP, 3=自底向上DP")
    while True:
        try:
            user_input = input("\n输入整数 n (q退出): ").strip().lower()
            if user_input in ['q', 'quit']:
                break
            n = int(user_input)
            if n < 0:
                print("错误: n>=0")
                continue
            method = input("选择方法 (1/2/3, 默认2): ").strip() or '2'
            FibonacciAnalyzer.reset_counters()
            start_time = time.time()
            if method == '1':
                stepwise = input("步进? (y/n): ").strip().lower() == 'y'
                result = FibonacciAnalyzer.recursive_fib(n, stepwise)
            elif method == '2':
                result = FibonacciAnalyzer.memoized_fib(n, verbose=True)
            elif method == '3':
                result = FibonacciAnalyzer.bottom_up_fib(n, verbose=True)
            else:
                print("错误: 选择 1/2/3")
                continue
            end_time = time.time()
            print(f"\nfib({n}) = {result}")
            print(f"耗时: {end_time - start_time:.4f}s")
        except ValueError:
            print("错误: 输入整数")
        except KeyboardInterrupt:
            break
