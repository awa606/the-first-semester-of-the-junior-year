# 使用：创建对象实例，蓝图变具体“房子”。
ss = SequenceStack()  # 使用：实例化，自动调用__init__。

# 使用：通过接口构建和操作对象。
ss.createStackByInput()  # 使用：调用交互方法，填充栈（用户输入驱动）。

print("栈内的元素为：", end='')  # 使用：外部打印提示。
ss.stackTraverse()  # 使用：调用遍历，查看当前状态（不改对象）。

print(f"\n栈顶的元素为: {ss.getTopStack()}")  # 使用：调用getTopStack获取值，嵌入打印。

print(f"栈出栈: {ss.popStack()}")  # 使用：调用popStack，修改对象并获取结果。

print(f"栈内的元素为: {ss.stackTraverse()}")  # 使用：再次遍历（注意返回None，实际打印行为）。
# 小建议：若想打印返回，可改stackTraverse返回字符串。

print(f"栈内的元素为: {ss.getStackLength()}")  # 使用：调用getStackLength，检查长度。