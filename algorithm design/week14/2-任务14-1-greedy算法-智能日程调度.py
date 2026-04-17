# -*- coding: utf-8 -*-
"""
Created on Mon Dec  8 15:11:41 2025

@author: Administrator
"""

class Activity:
    """
    活动类：定义一个基本的活动对象
    """
    def __init__(self, name, start, end):
        self.name = name
        self.start = start
        self.end = end

    def __repr__(self):
        return f"[{self.name}: {self.start}点-{self.end}点]"

class ActivityScheduler:
    """
    贪心调度器：用于安排不冲突的最大活动数量
    """
    def __init__(self):
        self.activities = []

    def add_activity(self, name, start, end):
        """添加待选活动"""
        if start >= end:
            print(f"⚠️ 警告: 活动 '{name}' 时间设置错误 (开始 >= 结束)，已忽略。")
            return
        self.activities.append(Activity(name, start, end))

    def solve(self):
        """
        核心贪心算法实现
        :return: list, 被选中的活动列表
        """
        if not self.activities:
            return []

        # 核心步骤 1: 必须按【结束时间】从小到大排序
        # key=lambda x: x.end 表示按照对象的 end 属性排序
        sorted_activities = sorted(self.activities, key=lambda x: x.end)

        selected_activities = []
        
        # 记录上一个被选中活动的结束时间，初始化为 0
        last_end_time = 0

        print(f"--- 开始调度 (总申请数: {len(self.activities)}) ---")
        
        # 核心步骤 2 & 3: 遍历并贪心选择
        for act in sorted_activities:
            # 如果当前活动的开始时间 >= 上一个活动的结束时间 -> 不冲突，选它！
            if act.start >= last_end_time:
                selected_activities.append(act)
                last_end_time = act.end # 更新结束时间线
                print(f"  ✅ 批准: {act} (结束最早，且不冲突)")
            else:
                # 冲突，跳过
                print(f"  ❌ 拒绝: {act} (与上一活动冲突)")

        return selected_activities

# --- 实际应用演示 ---
if __name__ == "__main__":
    scheduler = ActivityScheduler()

    # 添加一组测试数据 (模拟一天的社团活动申请)
    # 故意设置了一些长活动（如绘画社）和短活动
    scheduler.add_activity("早读会", 6, 8)
    scheduler.add_activity("数学角", 7, 9)    # 与早读冲突
    scheduler.add_activity("英语角", 8, 10)   # 接在早读后
    scheduler.add_activity("绘画社", 8, 12)   # 耗时太长，占用整个上午，可能会被贪心算法舍弃
    scheduler.add_activity("编程赛", 10, 12)  # 接在英语角后
    scheduler.add_activity("午休", 12, 14)
    scheduler.add_activity("辩论社", 13, 15)  # 与午休冲突
    scheduler.add_activity("篮球赛", 14, 16)  # 接在午休后

    # 执行贪心策略
    results = scheduler.solve()

    print("\n" + "="*30)
    print(f"🎉 最终排课结果 (共 {len(results)} 个):")
    for act in results:
        print(f"  📅 {act.name} ({act.start}:00 - {act.end}:00)")
