import sys

class GreedyCoinSolver:
    """
    贪心算法硬币找零求解器
    """
    def __init__(self, coin_denominations):
        """
        初始化求解器
        :param coin_denominations: list, 可用的硬币面额列表 (例如 [1, 5, 10, 25])
        """
        # 核心步骤1：确保面额从大到小排序，这是贪心策略的基础
        self.coins = sorted(coin_denominations, reverse=True)
    
    def solve(self, target_amount):
        """
        计算凑出目标金额所需的最少硬币数量（贪心策略）
        :param target_amount: int, 目标金额
        :return: dict, {面额: 数量} 的字典; 如果无法凑出返回 None
        """
        if target_amount < 0:
            print("错误：目标金额不能为负数")
            return None
            
        remaining = target_amount
        result = {} # 存储结果：{面额: 数量}
        
        print(f"--- 开始计算金额: {target_amount} ---")
        
        # 核心步骤2：遍历所有面额
        for coin in self.coins:
            if remaining == 0:
                break
                
            # 核心步骤3：贪心选择 - 当前面额能用多少个就用多少个
            if coin <= remaining:
                count = remaining // coin # 计算当前面额最大可用数量
                remaining = remaining % coin # 更新剩余金额
                
                result[coin] = count
                print(f"  > 选择面额 {coin}: {count} 个, 剩余金额: {remaining}")
        
        # 检查是否成功凑出
        if remaining != 0:
            print(f"  X 无法凑出完整金额，剩余: {remaining}")
            return None
            
        return result

    def print_summary(self, result):
        """格式化打印结果"""
        if not result:
            print("无法生成方案。")
            return
            
        total_coins = sum(result.values())
        print(f"\n✅ 最终方案 (总硬币数: {total_coins}):")
        for coin, count in result.items():
            print(f"   - 面额 {coin}: {count} 个")
        print("-" * 30)


# --- 实际应用示例 (Main Execution) ---
if __name__ == "__main__":
    # 场景 1: 经典的美元/人民币硬币体系 (贪心算法有效)
    # 面额: 25分(Quarter), 10分(Dime), 5分(Nickel), 1分(Penny)
    us_coins = [1, 5, 10, 25]
    solver = GreedyCoinSolver(us_coins)
    
    # 测试案例：凑 63 分
    # 预期: 25x2 + 10x1 + 1x3 = 6枚
    solution = solver.solve(63)
    solver.print_summary(solution)
    
    
    
    
    # --- 课堂互动：演示贪心算法的局限性 ---
if __name__ == "__main__":
    print("\n========= 贪心算法局限性演示 =========")
    
    # 定义一个非标准的硬币体系
    strange_coins = [1, 3, 4]
    solver_strange = GreedyCoinSolver(strange_coins)
    
    target = 6
    print(f"目标金额: {target}, 可用面额: {strange_coins}")
    
    # 贪心解法
    solution = solver_strange.solve(target)
    solver_strange.print_summary(solution)
    
    print("\n👨‍🏫 提问: 这是最少的吗？")
    print("💡 思考: 如果我们要凑 6 元，是不是 3 + 3 (2枚) 更好？")
    print("👉 结论: 贪心算法只看眼前利益(Local Optimum)，不一定能看到全局最优(Global Optimum)。")

# =============================================================================
#
#     
# 贪心策略：总是选当前最大的。
# 
# 优点：计算速度极快，逻辑简单。
# 
# 缺点：对于某些特定问题（如上面的 1,3,4 硬币组合），不能保证找到全局最优解。
# =============================================================================
