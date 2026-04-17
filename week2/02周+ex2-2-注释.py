# 定义一个顺序队列的类，体现了OOP的核心思想：将队列的相关数据（如数组、front和rear指针）和操作（如入队、出队）封装在一个类中，
# 便于管理和复用，同时隐藏内部实现细节，只暴露必要的接口给外部使用。

class SequenceQueue:
  
    # 类的构造函数（初始化方法），在OOP中，这是创建对象实例时自动调用的方法，用于初始化对象的属性。
      
    # 这里初始化了一个固定大小的队列，体现了封装：将队列的内部状态（如数组和指针）私有化管理。
    def __init__(self):
        # 定义队列的最大容量常量，体现了OOP中的属性定义，便于后续方法访问和修改。
        self.MaxQueueSize = 5
        
        # 创建一个列表作为底层存储结构，初始化为None的数组，长度为MaxQueueSize，体现了数据封装。
        self.s = [None for i in range( 0 , self.MaxQueueSize )]
       
        # 初始化队首指针front为0，指向队列前端，体现了OOP中对象的状态管理。        
        self.front = 0
        
        # 初始化队尾指针rear为0，指向队列后端，体现了OOP中对象的状态管理。
        self.rear = 0
        
    # 定义一个公共方法，用于判断队列是否为空。在OOP中，方法是类提供的接口，封装了内部逻辑（如比较front和rear）。
    # 这个方法返回布尔值，便于外部代码调用以检查队列状态，而无需直接访问私有属性。
    
   
    def isEmptyQueue(self):
        
        # 通过比较front和rear指针来判断队列是否为空，这是循环队列的基本判断逻辑。
        # 在OOP中，这种封装避免了外部直接操作self.front和self.rear，提高了代码的安全性。
        if self.front == self.rear:

            # 如果相等，则队列为空，设置标志变量。
            iQueue = True            
        else:
              
            # 如果不相等，则队列非空。
            iQueue = False  
        # 返回判断结果，体现了方法的返回值设计，便于调用者使用。
        return iQueue

    # 定义入队方法enQueue，接受一个参数x作为要入队的元素。在OOP中，这是类提供的公共接口，用于修改对象状态。
    # 方法内部封装了边界检查和数组操作，隐藏了实现细节。

    def enQueue(self, x):
        # 检查队列是否已满（rear < MaxQueueSize - 1），这是OOP封装的边界保护机制，防止无效操作。
        if self.rear < self.MaxQueueSize - 1:
            # 如果未满，后移rear指针，准备插入新元素，体现了队列的动态状态更新。
            self.rear = self.rear + 1
            # 将元素x存入数组的rear位置，这是核心的入队操作，封装在类方法中。
            self.s[self.rear] = x

            # 打印当前入队元素，用于调试或用户反馈，体现了OOP中方法的副作用设计。
            print(f"入队元素：{x}")
        
            # 如果队列已满，输出错误信息并返回，体现了OOP的异常处理（虽简单，但防止了无效状态）。
        else:
            print("队列已满")

            return   
            
      
        

      
   # 定义出队方法deQueue。在OOP中，这是另一个公共接口，用于从对象中移除并返回元素，封装了出队逻辑。

    
    def deQueue(self):
        # 检查队列是否为空，这是OOP封装的边界保护机制，防止无效操作。
        if self.isEmptyQueue():
            # 如果为空，输出错误信息并返回，体现了OOP的异常处理（虽简单，但防止了无效状态）。
            print("队列为空,无法出列")
            return
        else:
            x = self.s[self.front + 1]
            # 获取队首元素（front+1位置），并打印，用于调试或用户反馈。
            print(f"出队元素：", x )

            self.front = self.front + 1
            return x




    # 定义获取队首元素的方法getHead。在OOP中，这是只读接口，不修改对象状态，仅查询，体现了封装的读访问控制。
    def getHead(self):
        
        # 复用isEmptyQueue方法检查空状态，体现了OOP的代码复用性。
        if self.isEmptyQueue():
            # 如果为空，输出错误信息并返回，体现了OOP的异常处理（虽简单，但防止了无效状态）。
            print("队列为空")
            return
        else:
            # 如果非空，返回队首元素（front+1位置），不修改状态，纯查询操作。
            return self.s[self.front + 1]       
    
            

    # 定义一个辅助方法createQueueByInput，用于通过用户输入批量创建队列。在OOP中，这是便捷的工厂式方法，封装了交互逻辑。
    # 它调用enQueue方法，体现了方法间的协作和OOP的模块化设计。
    
    
    def createQueueByInput(self):
        # 提示用户输入元素，并读取第一条输入，启动循环。
        data = input("请输入队列元素（继续输入请按回车，输入#结束）：")
        # 使用while循环处理连续输入，直到遇到'#'结束标志，体现了方法的控制流封装。
        while data != '#':
            self.enQueue(data)
            # 调用enQueue方法入队当前data，复用已有接口，强化OOP的接口一致性。
            data = input("请输入队列元素（继续输入请按回车，输入#结束）：")
            # 继续提示并读取下一个输入，保持交互循环。
           
            


# 主程序入口，体现了OOP的应用：先实例化类对象，然后通过对象调用方法，实现队列功能。
# 这展示了OOP的实例化与多态潜力（虽简单，但可扩展）。
sq = SequenceQueue()  # 创建SequenceQueue类的实例对象sq，初始化队列状态。
sq.createQueueByInput()  # 通过对象sq调用createQueueByInput方法，填充队列数据。


print(f"队首元素：{sq.getHead()}")  # 通过对象调用getHead方法，查询并打印当前队首元素。
print(f"{sq.deQueue()}-出队")  # 通过对象调用deQueue方法，出队并打印出队元素。
print(f"队首元素：{sq.getHead()}")  # 再次调用getHead，展示出队后的新队首元素。

