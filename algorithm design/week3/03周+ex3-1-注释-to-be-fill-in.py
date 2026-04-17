# -*- coding: utf-8 -*-


# 定义一个简单的节点类，用于封装序列列表中的单个元素
# OOP思想：封装（Encapsulation） - 将数据（key和value）和潜在行为绑定在一起，形成一个独立的单元
class ListItem(object):
    
    # 构造函数：初始化ListItem实例
    # OOP思想：通过__init__方法实现对象的初始化，确保每个实例都有key和value属性
    def __init__(self, key, value):
        



# 定义排序序列列表类，用于管理一个可排序的序列
# OOP思想：抽象（Abstraction） - SortSequenceList类抽象了序列的创建、遍历和排序行为，提供统一接口隐藏内部实现细节
class SortSequenceList(object):
    # 构造函数：初始化SortSequenceList实例
    # OOP思想：实例化时创建SeqList列表属性，作为容器存储ListItem对象，实现组合（Composition）关系
    def __init__(self):
        # 初始化一个空列表，用于存储ListItem对象（索引0预留为哨兵）

  
  
  
    # 方法：通过用户输入创建序列列表
    # OOP思想：行为封装 - 该方法将数据输入逻辑封装在类内部，与类状态（SeqList）紧密耦合
    def CreateSequenceListByInput(self, nElement):
        # 添加哨兵节点（key=0, value=0），用于后续交换操作的临时存储，避免额外变量
        # OOP思想：哨兵模式（Sentinel）作为设计优化，体现了类的内部状态管理
       
       
        # 提示用户输入数据
        
        
        # 循环nElement次，逐个读取输入并创建ListItem对象
        
        

    # 方法：遍历并打印序列中的所有元素（从索引1开始，跳过哨兵）
    # OOP思想：多态潜力 - TraverseElementSet可被子类重写，实现不同遍历策略；当前体现信息隐藏，只暴露key
    def TraverseElementSet(self):




    # 方法：实现冒泡排序算法
    # OOP思想：单一职责（Single Responsibility） - 该方法专注排序逻辑，依赖类的内部状态和辅助方法
    # 冒泡排序算法
    
    def BubbleSort(self):
        # 获取序列长度（包括哨兵）
        SeqListLen = len(self.SeqList)
        
        # 外层循环：控制排序轮次（pass_num从1到SeqListLen-2）
        
        # OOP思想：循环变量命名反映语义，提高可读性；体现了算法的抽象表示
        
            # 打印当前轮次的分隔线，便于可视化
            
            
            # 内层循环：控制当前轮次的比较范围（从1到SeqListLen - pass_num - 1）
            # OOP思想：嵌套循环封装了排序的核心逻辑，隐藏了O(n²)复杂度的细节
           
                # 打印当前比较的索引，便于调试
                
                # 如果后一个元素key小于前一个（相邻比较），则交换
                
                    # 使用哨兵临时存储前一个key（三步交换）
                    
                    # 前一个key = 后一个key
                    
                    # 后一个key = 哨兵（原前一个key）
                    
                    
            # 打印当前轮次后的序列分隔线
           
            # 调用TraverseElementSet打印当前序列状态
            # OOP思想：方法复用 - 依赖类的其他方法，避免代码重复


# 程序入口：如果直接运行此脚本，则执行以下代码
if __name__ == '__main__':
    # 创建SortSequenceList实例
    # OOP思想：实例化类，体现了面向对象的“对象创建”原则
    
    # 调用CreateSequenceListByInput创建7个元素的序列
    
    # 打印初始序列的分隔线
    
    # 遍历并打印初始序列
   
    # 执行冒泡排序
    
    # 打印最终结果的分隔线
    
    # 遍历并打印最终排序序列
    