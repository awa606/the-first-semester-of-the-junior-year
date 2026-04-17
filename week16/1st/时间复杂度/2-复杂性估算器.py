# -*- coding: utf-8 -*-
"""
Created on Mon Dec 22 10:55:55 2025

@author: Administrator
"""

class ComplexityEstimator:
    """
    复杂性估算器：演示为什么低阶项和常数在 N 很大时可以忽略。
    """
    
    @staticmethod
    def compare_growth(n):
        """
        计算两种复杂度的真实步数：
        算法 A (复杂型): 3*n^2 + 50*n + 1000
        算法 B (纯粹型): n^2
        """
        # 算法 A 的总步数
        steps_a = 3 * (n**2) + 50 * n + 1000
        
        # 算法 B 的总步数 (大 O 关注的核心)
        steps_b = n**2
        
        # 计算比例
        ratio = steps_a / steps_b
        
        print(f"当 N = {n:<10} | A步数: {steps_a:<15} | B步数: {steps_b:<15} | A是B的 {ratio:.2f} 倍")

# --- 课堂演示 ---
if __name__ == "__main__":
    
    print("=== 为什么我们只关注最高阶项？ ===")
    
    estimator = ComplexityEstimator()
    
    # 测试不同的 N
    test_sizes = [10, 100, 1000, 10000, 100000]
    
    for size in test_sizes:
        estimator.compare_growth(size)
