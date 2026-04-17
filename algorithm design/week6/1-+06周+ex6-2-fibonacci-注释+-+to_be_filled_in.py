# -*- coding: utf-8 -*-
"""
Created on Thu Oct 30 17:21:15 2025

@author: Administrator
"""

import time  # 用于步进停顿演示

class FibonacciDP:
    def __init__(self):
        # 初始化为空DP数组（自底向上表格：索引i -> fib(i)）
        self.dp = []
        
        # 记录最大计算索引，初始-1（未填充）
        self.max_calculated = -1
        

    def calculate(self, n):
        """
        计算第n个斐波那契数，使用自底向上动态规划
        :param n: 非负整数，下标
        :return: fib(n)
        """
        if n < 0:
            raise ValueError("n必须是非负整数")
        if n <= self.max_calculated:
            return self.dp[n]

        
        # 扩展DP数组到n+1（避免重置，保留历史值）
        current_len = len(self.dp)
        
        if current_len < n + 1:
            self.dp += [0] * (n + 1 - current_len)  # 扩展尾部为0
            print(f"调试: 扩展dp到长度{n+1}，原len={current_len}")  # 数组实际扩容日志
        
        # 确保基例
        if self.max_calculated < 0:
            self.dp[0] = 0
        if self.max_calculated < 1 and n >= 1:
            self.dp[1] = 1
            
        
        # 自底向上填充从(max_calculated+1)到n
        start_fill = max(self.max_calculated + 1, n)
        
        for i in range(start_fill, n + 1):
            # 状态转移方程
            
            print(f"调试: 填充 dp[{i}] = {self.dp[i-1]} + {self.dp[i-2]} = {self.dp[i]}")
        
        self.max_calculated = n  # 更新已计算的最大索引
        print(f"调试: calculate({n})完成，dp[:{n+1}] = {self.dp[:n+1]}")
        return self.dp[n]

    def stepwise_calculate(self, n):
        """
        步进计算第n个斐波那契数，动态打印填充过程（每步停顿1秒）
        :param n: 非负整数，下标
        :return: fib(n)
        """
        if n < 0:
            raise ValueError("n必须是非负整数")
        
        print(f"步进计算fib({n}) - 自底向上动态规划演示：")
        # 每次演示都重置表格
        self.dp = [0] * (n + 1)
        
        # 基例演示
        self.dp[0] = 0
        print(f"步1: 基例 dp[0] = 0 (表格: {self.dp[:1]})")
        time.sleep(1)
        
        if n >= 1:
            self.dp[1] = 1
            print(f"步2: 基例 dp[1] = 1 (表格: {self.dp[:2]})")
            time.sleep(1)
        
        # 步进填充
        for i in range(2, n + 1):
            
            print(f"步{i}: dp[{i}] = dp[{i-1}] + dp[{i-2}] = {self.dp[i-1]} + {self.dp[i-2]} = {self.dp[i]} (表格: {self.dp[:i+1]})")
            
        
        temp_max = n  # 步进演示计算的最大值
        
        print(f"完成！fib({n}) = {self.dp[n]} (完整DP表: {self.dp})\n")
        # 用 temp_max 和 max_calculated 的最大值更新主缓存索引（确保主状态最全）
        self.max_calculated = max(self.max_calculated, temp_max)
        
        print(f"调试: 使用temp_max={temp_max}，同步更新self.max_calculated={self.max_calculated}")
        return self.dp[n]

    def print_table(self):
        """打印当前DP表格，展示已填充状态，仅到max_calculated索引（若有扩展部分提示）。"""
        if not self.dp:
            print("DP表为空，未计算。")
            return
        print("当前DP表格（自底向上填充结果）：")
        actual_len = min(len(self.dp), self.max_calculated + 1)
        # 打印已填充部分
        for i in range(actual_len):
            print(f"dp[{i}] = {self.dp[i]}")
        if len(self.dp) > actual_len:
            print(f"... (扩展部分未填: dp[{actual_len}] 到 dp[{len(self.dp)-1}] = 0)")
        print()

    @staticmethod
    def recursive_fib(n):
        """
        递归基准解法，用于效率对比
        :param n: 非负整数
        :return: fib(n)
        """
        if n <= 1:
            return n
        

    def compare_efficiency(self, n):
        """
        比较动态规划与递归效率（输出运行时间）用于教学演示
        """
        import time  
        start = time.time()
        dp_result = self.calculate(n)
        dp_time = time.time() - start
        
        start = time.time()
        rec_result = self.recursive_fib(n)
        rec_time = time.time() - start
        
        print(f"fib({n}): DP = {dp_result} (时间: {dp_time:.6f}s), 递归 = {rec_result} (时间: {rec_time:.6f}s)")
        print("DP效率提升显著（线性 vs 指数）！\n")


# 使用示例
if __name__ == "__main__":
    fib = FibonacciDP()
    
    # 步进演示，每步1秒停顿，完成后用temp_max同步主状态
    
    fib.stepwise_calculate(5)    # 步进打印+缓存同步
    fib.stepwise_calculate(15)   # 演示更大规模结果
    
    # 之后的标准调用会直接复用已填表格
    print(fib.calculate(10))     # 输出: 55，利用已缓存数据
    print(fib.calculate(3))      # 输出: 2，直接命中缓存
    print(fib.calculate(15))     # 输出: 610，利用已缓存数据
    
    # 打印填充状态表
    fib.print_table()
    
    # 效率对比（DP与递归算法时间比较）
    fib.compare_efficiency(30)
