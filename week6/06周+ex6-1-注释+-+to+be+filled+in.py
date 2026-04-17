################################
#算法1-1 递归代码实现
##############################
def fibonacci(n):
    """
    使用简单的递归方法计算斐波那契数。
    """
    # 初始条件（或称“递归的出口”）
    if n <= 1:  # 递归的出口
        return n
    
    
    # 递推关系：F(n) = F(n-1) + F(n-2)
    return fibonacci(n-1) + fibonacci(n-2)
    
 
# --- 测试代码 ---
print(fibonacci(6))  # 输出: 8
print(fibonacci(10)) # 输出: 55

print(fibonacci(20)) # 输出: ？

#print("",fibonacci(50)) # 输出: ？ ？




###################################
#算法1-2 动态规划优化斐波那契数列计算
###################################

class Fibonacci:
    def __init__(self):
        self.memo = {}  # 初始化备忘录

    def calculate(self, n):
        # (1) 检查备忘录
        if n in self.memo:  # 检查备忘录
            return self.memo[n]
        
        
        # 处理初始条件
        if n <= 1:  # 处理初始条件
            return n
        
        
        # (2) 递归计算并存储结果
        result = self.calculate(n-1) + self.calculate(n-2)
        self.memo[n] = result
        return result
               
        
    def clear_memo(self):
        """清空备忘录"""
        self.memo = {}
        


# --- 测试代码 ---
if __name__ == "__main__":
    fib = Fibonacci()  # 创建实例
    print(f"fib(10) = {fib.calculate(10)}")  # 输出: fib(10) = 55
    fib.clear_memo()   # 清空备忘录
    print(f"fib(50) = {fib.calculate(50)}")  # 输出: fib(50) = 12586269025
    
