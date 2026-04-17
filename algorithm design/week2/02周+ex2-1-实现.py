class SequenceStack:
    def __init__(self):
        self.MaxStackSize = 10  # 实现：具体初始化属性值。
        self.s = [None for x in range(0, self.MaxStackSize)]  # 实现：创建固定大小数组，填充None。
        self.top = -1  # 实现：设置初始空栈状态。

    def isEmptyStack(self):  # 实现：方法体——检查top值。
        if self.top == -1:  # 实现：条件判断逻辑。
            iTop = True
        else:
            iTop = False
        return iTop  # 实现：返回结果。

    def pushStack(self, x):  # 实现：入栈逻辑。
        if self.top < self.MaxStackSize - 1:  # 实现：边界检查（栈满？）。
            self.top = self.top + 1  # 实现：更新指针。
            self.s[self.top] = x  # 实现：赋值元素到数组。
        else:
            print("栈满")  # 实现：错误处理。
            return

    # ... 其他方法类似：popStack实现出栈更新，stackTraverse实现for循环打印，等等。
    def createStackByInput(self):  # 实现：交互逻辑。
        data = input("请输入元素(继续输入请按回车，结束输入请按“#”)：")  # 实现：输入获取。
        while data != '#':  # 实现：循环控制。
            self.pushStack(data)  # 实现：调用其他方法（方法间复用）。
            data = input("请输入元素：")