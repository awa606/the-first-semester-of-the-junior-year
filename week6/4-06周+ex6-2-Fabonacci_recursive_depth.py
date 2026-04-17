#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu Oct 30 22:39:06 2025

@author: harold
"""

import time

class FibonacciAnalyzer:
    _call_counter = 0
    _max_depth = 0

    @staticmethod
    def recursive_fib(n, stepwise: bool = False, depth: int = 0) -> int:
        """
        改进递归斐波那契：可选步进演示，显示递归层级
        :param n: 非负整数
        :param stepwise: True=步进打印
        :param depth: 当前递归深度，根层为0
        :return: fib(n)     
        """
        if n < 0:
            raise ValueError("n必须是非负整数")
        FibonacciAnalyzer._call_counter += 1  # 全局调用计数器
        FibonacciAnalyzer._max_depth = max(FibonacciAnalyzer._max_depth, depth)

        if stepwise:
            indent = "  " * depth  # 缩进体现“树层级”
            print(f"{indent}→ 进入 fib({n}) (调用#{FibonacciAnalyzer._call_counter}, 深度{depth})")
            time.sleep(0.15)

        if n <= 1:
            if stepwise:
                indent = "  " * depth
                print(f"{indent}  基例: fib({n}) 返回 {n}")
                time.sleep(0.15)
            return n

        if stepwise:
            indent = "  " * depth
            print(f"{indent}  分支: 调用 fib({n-1}) 和 fib({n-2})...")
            time.sleep(0.15)

        left = FibonacciAnalyzer.recursive_fib(n - 1, stepwise, depth + 1)
        right = FibonacciAnalyzer.recursive_fib(n - 2, stepwise, depth + 1)
        result = left + right

        if stepwise:
            indent = "  " * depth
            print(f"{indent}← 返回: fib({n-1})={left} + fib({n-2})={right} = {result}")
            time.sleep(0.15)

        return result

    @staticmethod
    def reset_counters():
        FibonacciAnalyzer._call_counter = 0
        FibonacciAnalyzer._max_depth = 0

if __name__ == "__main__":
    print("=== Fibonacci递归演示（递归层级自动增长）===")
    while True:
        try:
            user_input = input("\n输入n (q退出): ").strip().lower()
            if user_input in ['q', 'quit']:
                break
            n = int(user_input)
            if n < 0:
                print("错误: n>=0")
                continue
            stepwise = input("步进? (y/n): ").strip().lower() == 'y'
            FibonacciAnalyzer.reset_counters()
            start_time = time.time()
            result = FibonacciAnalyzer.recursive_fib(n, stepwise, depth=0)
            end_time = time.time()
            print(f"\nfib({n}) = {result}")
            print(f"总调用次数: {FibonacciAnalyzer._call_counter}")
            print(f"最大递归深度: {FibonacciAnalyzer._max_depth}")
            print(f"耗时: {end_time - start_time:.4f}s")
        except Exception as e:
            print("错误:", e)
