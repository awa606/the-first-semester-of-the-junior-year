# -*- coding: utf-8 -*-
"""
Created on Mon Dec 22 11:23:19 2025

@author: Administrator
"""

class RobotMemoryManager:
    """
    机器人内存管理器演示
    展示不同算法逻辑下，额外内存空间（辅助空间）的变化。
    """

    def __init__(self, sensor_data):
        self.raw_data = sensor_data  # 输入数据 N
        self.n = len(sensor_data)

    def reactive_control(self):
        """
        O(1) 空间：反应式控制
        逻辑：只读取当前传感器的最大值，不做额外存储。
        """
        max_signal = 0  # 辅助空间：1个变量
        for val in self.raw_data:
            if val > max_signal:
                max_signal = val
        return max_signal

    def map_recording(self):
        """
        O(N) 空间：轨迹地图记录
        逻辑：将处理后的所有点位存入新列表。
        """
        processed_map = []  # 辅助空间：创建一个新列表，长度随 N 增加
        for val in self.raw_data:
            # 模拟某种计算并存储
            processed_map.append(val * 0.5)
        return processed_map

    def relationship_matrix(self):
        """
        O(N^2) 空间：多机器人协作/距离矩阵
        逻辑：记录每两个点之间的相互距离。
        """
        # 辅助空间：创建一个 N x N 的二维矩阵
        matrix = [[0] * self.n for _ in range(self.n)]
        
        for i in range(self.n):
            for j in range(self.n):
                # 计算点 i 和点 j 的某种关联
                matrix[i][j] = self.raw_data[i] - self.raw_data[j]
        return matrix

# --- 课堂互动演示 ---
if __name__ == "__main__":
    
    # 模拟 1000 个传感器数据
    sensors = [i for i in range(1000)]
    manager = RobotMemoryManager(sensors)
    
    print(f"数据量 N = {len(sensors)}")
    print(f"1. 反应式控制（变量数）: 恒定几个变量 -> O(1)")
    print(f"2. 地图记录（元素数）: 增加到 {len(sensors)} 个 -> O(N)")
    print(f"3. 关联矩阵（元素数）: 增加到 {len(sensors)**2} 个 -> O(N²)")
