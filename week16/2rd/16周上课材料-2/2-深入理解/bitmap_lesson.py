# -*- coding: utf-8 -*-
"""
Created on Thu Dec 25 14:03:27 2025

@author: Administrator
"""

import sys
import random

class SimpleBitmap:
    """
    一个用于教学的极简位图实现。
    它演示了如何用最基础的 bytearray 来模拟 bit 操作。
    """
    def __init__(self, size):
        self.size = size
        # 计算需要多少个字节 (1 byte = 8 bits)
        # 例如存 10 个数，需要 ceil(10/8) = 2 bytes
        self.byte_count = (size + 7) // 8
        self.bitmap = bytearray(self.byte_count)

    def set(self, n):
        """将第 n 位设为 1 (标记存在/出勤)"""
        if n >= self.size:
            raise ValueError(f"ID {n} 超出范围 (最大 {self.size-1})")
        
        # 核心公式 1: 找到第几个字节 (Byte Index)
        byte_idx = n // 8
        # 核心公式 2: 找到字节内的第几位 (Bit Offset)
        bit_offset = n % 8
        
        # 使用位运算 OR (|) 将对应位置 1
        # 1 << bit_offset: 将 1 左移 offset 位，例如 1 << 2 变成 00000100
        self.bitmap[byte_idx] |= (1 << bit_offset)

    def get(self, n):
        """检查第 n 位是否为 1"""
        if n >= self.size: return False
        byte_idx = n // 8
        bit_offset = n % 8
        
        # 使用位运算 AND (&) 检查对应位
        return (self.bitmap[byte_idx] & (1 << bit_offset)) != 0

    def visualize(self, limit=64):
        """可视化前 limit 个位，方便观察"""
        print(f"\n[内存可视化] 前 {limit} 位状态 (每8位一组):")
        bits = []
        for i in range(min(self.size, limit)):
            val = '1' if self.get(i) else '0'
            # 颜色高亮: 1 为绿色，0 为灰色 (ANSI 转义码)
            color_val = f"\033[92m{val}\033[0m" if val == '1' else f"\033[90m{val}\033[0m"
            bits.append(color_val)
            
            if (i + 1) % 8 == 0:
                print("".join(bits[-8:]) + " ", end="")
        print("\n")

def memory_competition():
    
    """内存大比拼：位图 vs 列表"""
    N = 1000000 # 模拟 100 万个学生
    attendance_list = [i for i in range(N) if i % 2 == 0] # 存 50 万个 int
    
    # Python 的 int 对象开销很大
    list_memory = sys.getsizeof(attendance_list) + sum(sys.getsizeof(i) for i in attendance_list)
    
    # 位图只需要 N 个 bit
    bitmap = SimpleBitmap(N)
    
    for i in range(N):
        if i % 2 == 0: bitmap.set(i)
    bitmap_memory = sys.getsizeof(bitmap.bitmap)

    print("-" * 50)
    print(f"🔥 内存大比拼 (存储 {N} 个学生状态) 🔥")
    print(f"1. 传统 List[int]: {list_memory / 1024 / 1024:.2f} MB")
    print(f"2. 位图 (Bitmap):  {bitmap_memory / 1024 / 1024:.2f} MB")
    print(f"🚀 结论: 位图节省了 {list_memory / bitmap_memory:.1f} 倍的内存！")
    print("-" * 50)

# --- 教学演示主程序 ---
if __name__ == "__main__":
    # 场景：一个班级有 20 个学生，ID 从 0 到 19
    print("🎓 场景：学生出勤统计 (0=缺勤, 1=出勤)")
    
    bm = SimpleBitmap(20)
    
    # 模拟打卡
    present_students = [1, 5, 8, 12, 19]
    print(f"打卡学生 ID: {present_students}")
    
    for sid in present_students:
        bm.set(sid)

    # 1. 可视化查看底层位
    bm.visualize()

    # 2. 查询特定学生
    check_id = 5
    status = "✅ 出勤" if bm.get(check_id) else "❌ 缺勤"
    print(f"查询 ID {check_id}: {status}")
    

    check_id = 3
    status = "✅ 出勤" if bm.get(check_id) else "❌ 缺勤"
    print(f"查询 ID {check_id}: {status}")

    # 3. 进阶：内存对比
    input("\n按回车键查看百万级数据内存对比...")
    memory_competition()
