"""
    练习14-1: 滑动窗口基础练习
"""

from collections import deque


class SlidingWindow:
    """滑动窗口基础实现"""

    def __init__(self, size):
        self.size = size
        self.window = deque(maxlen=size)
        self.sum = 0

    def add(self, value):
        """添加元素到滑动窗口"""
        if len(self.window) == self.size:
            self.sum -= self.window[0]
        self.window.append(value)
        self.sum += value

    def getSum(self):
        """获取窗口内元素的和"""
        return self.sum

    def getAverage(self):
        """获取窗口内元素的平均值"""
        if len(self.window) == 0:
            return 0
        return self.sum / len(self.window)

    def getMax(self):
        """获取窗口内元素的最大值"""
        if len(self.window) == 0:
            return None
        return max(self.window)

    def getMin(self):
        """获取窗口内元素的最小值"""
        if len(self.window) == 0:
            return None
        return min(self.window)


def findMaxSumSubarray(arr, k):
    """找到长度为k的子数组的最大和"""
    if len(arr) < k:
        return None

    window = SlidingWindow(k)

    # 初始化窗口
    for i in range(k):
        window.add(arr[i])

    maxSum = window.getSum()

    # 滑动窗口
    for i in range(k, len(arr)):
        window.add(arr[i])
        currentSum = window.getSum()
        maxSum = max(maxSum, currentSum)

    return maxSum


def findLongestSubstringWithKDistinct(s, k):
    """找到包含最多k个不同字符的最长子串"""
    if not s or k == 0:
        return 0

    charCount = {}
    left = 0
    maxLength = 0

    for right in range(len(s)):
        # 添加右指针字符
        charCount[s[right]] = charCount.get(s[right], 0) + 1

        # 收缩左指针直到满足条件
        while len(charCount) > k:
            charCount[s[left]] -= 1
            if charCount[s[left]] == 0:
                del charCount[s[left]]
            left += 1

        maxLength = max(maxLength, right - left + 1)

    return maxLength


def main():
    """主函数 - 演示滑动窗口练习"""
    # 1. 基础滑动窗口演示
    print("--- 1. 基础滑动窗口演示 ---")
    window = SlidingWindow(3)

    test_data = [1, 3, 5, 2, 8, 9, 4]
    print(f"测试数据: {test_data}")

    for i, value in enumerate(test_data):
        window.add(value)
        print(
            f"添加 {value}: 和={window.getSum()}, 平均值={window.getAverage():.2f}, "
            f"最大值={window.getMax()}, 最小值={window.getMin()}, 窗口={list(window.window)}")

    # 2. 最大子数组和
    print("\n--- 2. 最大子数组和 ---")
    arr = [2, 1, 5, 1, 3, 2]
    k = 3
    result = findMaxSumSubarray(arr, k)
    print(f"数组: {arr}")
    print(f"长度为 {k} 的子数组最大和: {result}")

    # 3. 最长子串
    print("\n--- 3. 最长子串 ---")
    s = "abcedeeede"
    k = 2
    result = findLongestSubstringWithKDistinct(s, k)
    print(f"字符串: '{s}'")
    print(f"包含最多 {k} 个不同字符的最长子串长度: {result}")


if __name__ == '__main__':
    main()
