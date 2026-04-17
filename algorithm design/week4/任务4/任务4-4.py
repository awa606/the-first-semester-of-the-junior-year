"""
    任务4-4 拓展任务 - 第一个错误的版本
"""
import random
import unittest


class Solution(object):
    n = None  # 多少个版本
    badVersion = None  # 随机生成一个第一个错误的版本
    counter = 0  # 查询次数

    def __init__(self, seed: int, n: int):
        random.seed(seed)
        self.n = n
        self.badVersion = random.randint(1, n)
        # print(f"当前错误版本：{self.badVersion}")

    def isBadVersion(self, version: int) -> bool:
        self.counter += 1
        if version < self.badVersion:
            return False
        else:
            return True

    def firstBadVersion(self) -> tuple:
        # 这里补全代码
        pass
        # 示例代码 (删除)
        left, right = 1, self.n
        while left < right:
            mid = (left + right) // 2
            # print(f"self.isBadVersion({mid}) : {self.isBadVersion(mid)}")
            if self.isBadVersion(mid):
                right = mid
            else:
                left = mid + 1
        return left, self.counter


class TestBracketValidator(unittest.TestCase):
    def test_2025_100(self):
        topCounter = 10
        s = Solution(2025, 100)
        result = s.firstBadVersion()
        self.assertTrue(result[0] == s.badVersion, f"查询值失败,要求返回值:{s.badVersion},实际返回值:{result[0]}")
        self.assertTrue(result[1] <= topCounter, f"查询次数过多: {result[1]}次,要求少于{topCounter}次。")

    def test_888_100(self):
        topCounter = 10
        s = Solution(888, 100)
        result = s.firstBadVersion()
        self.assertTrue(result[0] == s.badVersion, f"查询值失败,要求返回值:{s.badVersion},实际返回值:{result[0]}")
        self.assertTrue(result[1] <= topCounter, f"查询次数过多: {result[1]}次,要求少于{topCounter}次。")

    def test_150_1000(self):
        topCounter = 13
        s = Solution(150, 1000)
        result = s.firstBadVersion()
        self.assertTrue(result[0] == s.badVersion, f"查询值失败,要求返回值:{s.badVersion},实际返回值:{result[0]}")
        self.assertTrue(result[1] <= topCounter, f"查询次数过多: {result[1]}次,要求少于{topCounter}次。")

    def test_2025_10000(self):
        topCounter = 18
        s = Solution(2025, 10000)
        result = s.firstBadVersion()
        self.assertTrue(result[0] == s.badVersion, f"查询值失败,要求返回值:{s.badVersion},实际返回值:{result[0]}")
        self.assertTrue(result[1] <= topCounter, f"查询次数过多: {result[1]}次,要求少于{topCounter}次。")

    def test_2025_99999999(self):
        topCounter = 35
        s = Solution(2025, 99999999)
        result = s.firstBadVersion()
        self.assertTrue(result[0] == s.badVersion, f"查询值失败,要求返回值:{s.badVersion},实际返回值:{result[0]}")
        self.assertTrue(result[1] <= topCounter, f"查询次数过多: {result[1]}次,要求少于{topCounter}次。")


if __name__ == '__main__':
    unittest.main()
