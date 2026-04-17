# 数据元素类型，封装关键字
class StaticTableElement(object):
    
        self.key = key  # 关键字属性


# 静态查找表的顺序存储
class StaticTable(object):
    
           # 存储元素的列表
        self.length = 0  # 有效元素数量

    def CreateSequenceTable(self, elements):
          # 记录元素数量
        
            # 将列表中的每个元素封装成StaticTableElement对象，加入data
            

    def TraverseSequenceTable(self):
        # 输出整个静态查找表中的元素的关键字
        print("待排序列表为：")
        
            print(self.data[i].key, end="\t")
        

    # 折半查找算法，输入关键字，找到则返回索引，否则False
    def BinarySearch(self, key):
        
        while low <= high:
             # 计算中间位置
            
                # 找到关键字，返回索引
               
          
                # 关键字小于中间元素，缩小查找区间到左半边
               
            
                # 关键字大于中间元素，缩小查找区间到右半边
                
        # 未找到，返回False
        return False


# 主程序部分
STdata = [3, 8, 10, 12, 15, 18, 20, 25, 30, 36, 48, 67, 89, 120]
STdata.sort()  # 确保列表按升序排列，折半查找要求有序序列
ST = StaticTable()  # 创建静态查找表对象
ST.CreateSequenceTable(STdata)  # 初始化表数据
ST.TraverseSequenceTable()  # 输出表内容

# 循环查询用户输入的关键字
while True:
    
    if (iKey == '#'):
         # 输入#退出查询
      # 转换为整数类型
      # 折半查找关键字在表中的位置
    if STPos is False:
       
    else:
       
