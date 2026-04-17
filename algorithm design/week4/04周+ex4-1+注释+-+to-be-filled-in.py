# -*- coding: utf-8 -*-



class ListItem(object):
    def __init__(self, key, value):
        # key 存放排序关键字，value可存放元素原始位置



class SortSequenceList(object):
    
        # 存储序列的列表，索引0位置预留作哨兵
        self.SeqList = []

    def CreateSequenceListByInput(self, nElement):
        # 初始化哨兵元素，key赋为0，用于快速排序的辅助
        
        print("请输入数据：")
        # 依次输入nElement个元素，存入SeqList，value标记原始位置




    def TraverseElementSet(self):
        # 遍历输出SeqList中除哨兵位置外的所有元素的key
        
            print(self.SeqList[i].key)

    # 快速排序中的一次划分操作，实现了调整分区
    def AdjustPartition(self, low, high):
        
        # 将基准元素（pivot）暂存到哨兵位置0
       
        while left < right:
            # 从右往左找第一个小于pivot的元素
           
            # 将该元素移到左边
           
            # 从左往右找第一个大于pivot的元素
           
            # 将该元素移到右边
           
        # 把pivot放回分区边界位置
       
        # 返回pivot的最终位置
        return left

    # 递归快速排序函数，排序区间为[low, high]
    def QuickSort(self, low, high):
        
            # 先对区间进行一次划分
            
            # 分别递归排序左半区和右半区
           


if __name__ == '__main__':
    SL = SortSequenceList()
    # 创建带有10个元素的序列（用户输入）
    SL.CreateSequenceListByInput(10)
    # 对序列进行快速排序
    SL.QuickSort(1, 10)
    print('排序算法结果为:')
    # 输出排序后的值
    SL.TraverseElementSet()
