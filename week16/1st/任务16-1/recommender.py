"""
    推荐系统基类实现
"""

import random
from typing import Optional
from dataManager import *
from collections import deque


class UserInterestTracker:
    """用户兴趣跟踪器 - 使用滑动窗口统计最近浏览视频的兴趣偏好"""

    def __init__(self, windowSize=10):
        self.windowSize = windowSize  # 滑动窗口大小
        self.recentVideos = deque(maxlen=windowSize)  # 最近浏览的视频队列
        self.interestKeywords = {}  # 兴趣关键词统计
        self.windowStart = 0  # 窗口起始位置
        self.windowEnd = 0  # 窗口结束位置

    def addVideo(self, video: Video):
        """添加用户浏览的视频到滑动窗口"""
        # 添加视频到队列
        self.recentVideos.append(video)

        # 更新窗口指针
        if len(self.recentVideos) > self.windowSize:
            # 移除最旧的视频
            oldVideo = self.recentVideos.popleft()
            self.__removeVideoKeywords(oldVideo)
            self.windowStart += 1
        else:
            self.windowEnd += 1

        # 添加新视频的关键词
        self.__addVideoKeywords(video)

    def __addVideoKeywords(self, video: Video):
        """添加视频关键词到兴趣统计"""
        for tag in video.tags:
            if tag in self.interestKeywords:
                self.interestKeywords[tag] += 1
            else:
                self.interestKeywords[tag] = 1

    def __removeVideoKeywords(self, video: Video):
        """从兴趣统计中移除视频关键词"""
        for tag in video.tags:
            if tag in self.interestKeywords:
                self.interestKeywords[tag] -= 1
                if self.interestKeywords[tag] <= 0:
                    del self.interestKeywords[tag]

    def getCurrentInterests(self, top_k=5) -> list:
        """获取当前窗口内的兴趣偏好（按频率排序）"""
        sortedInterests = sorted(
            self.interestKeywords.items(),
            key=lambda x: x[1],
            reverse=True
        )
        return sortedInterests[:top_k]

    def getWindowInfo(self):
        """获取滑动窗口信息"""
        return {
            'windowSize': self.windowSize,
            'current_count': len(self.recentVideos),
            'windowStart': self.windowStart,
            'windowEnd': self.windowEnd,
            'recentVideos': [v.videoId for v in self.recentVideos]
        }


class Recommender:
    """基类"""

    def __init__(self, userManager, videoManager):
        self.userManager = userManager
        self.videoManager = videoManager

    def recommend(self, user: Optional[User], limit: int):
        raise NotImplementedError


class HashRecommender(Recommender):
    """随机推荐"""

    def __init__(self, userManager, videoManager):
        super().__init__(userManager, videoManager)

    def recommend(self, user: Optional[User], limit: int):
        # 简单实现：返回随机热门的limit个视频（后续扩展）
        return random.sample(list(self.videoManager.videos.items()), limit)


class GreedyRecommender(Recommender):
    def __init__(self, userManager, videoManager, alpha=0.6):
        """
        :param alpha: 兴趣匹配权重 (0-1)，1表示只考虑兴趣匹配，0表示只考虑热度
        """
        super().__init__(userManager, videoManager)
        self.alpha = alpha

    def recommend(self, user: User, limit: int) -> list:
        """
        基于贪心算法的推荐实现
        :param user: 目标用户
        :param limit: 推荐数量
        :return: 推荐视频列表
        """
        # 计算所有视频的贪心得分
        scoredVideos = []
        allVideos = list(self.videoManager.videos.values())

        # 计算最大得分用于归一化
        maxEngagement = max(v.engagementScore for v in allVideos)

        for video_ in allVideos:
            # 计算兴趣匹配度
            similarity = video_.similarity(user.getInterestTags(5))

            # 计算归一化热度得分
            normalizedEngagement = video_.engagementScore / maxEngagement

            # 贪心综合得分 = α*兴趣匹配度 + (1-α)*热度得分
            greedyScore = (self.alpha * similarity +
                           (1 - self.alpha) * normalizedEngagement)

            scoredVideos.append((video_, greedyScore))

        # 步骤3: 按贪心得分降序排序（贪心选择核心）
        scoredVideos.sort(key=lambda x: x[1], reverse=True)

        # 步骤4: 返回Top-K结果
        return [video_ for video_, _ in scoredVideos[:limit]]


class TwoPointerRecommender(Recommender):
    def __init__(self, userManager, videoManager, minSimilarity=0.3):
        """
        :param minSimilarity: 最小关联度
        """
        super().__init__(userManager, videoManager)
        self.minSimilarity = minSimilarity

    def recommend(self, interestTags: list, limit: int = None) -> list:
        """
        基于兴趣标签和双指针算法，在视频序列中找到兴趣高度匹配的最长连续子序列
        :param interestTags: 用户兴趣标签列表
        :param limit: 限制返回的视频数量（可选）
        """

        videoSequence = list(self.videoManager.videos.values())
        n = len(videoSequence)
        start = 0
        max_len = 0
        best_range = (0, 0)

        def isSimilar(video: Video) -> bool:
            sim = video.similarity(interestTags)
            return sim >= self.minSimilarity

        # 双指针滑动窗口
        for end in range(n):
            if not isSimilar(videoSequence[end]):
                # 当前视频兴趣不符合要求，窗口清空
                start = end + 1
                continue

            # 当前视频符合兴趣，将其纳入窗口
            if end - start + 1 > max_len:
                max_len = end - start + 1
                best_range = (start, end)

        # 最优推荐子序列
        recommendedVideos = videoSequence[best_range[0]:best_range[1] + 1]

        # 如果有 limit 参数则截断
        if limit:
            recommendedVideos = recommendedVideos[:limit]

        return recommendedVideos


def main():
    loadData = LoadData("./data.csv")

    # 获取测试用户
    testUser = User(2, "李四")
    print(f"测试用户: {testUser}")

    tracker = UserInterestTracker(windowSize=10)
    # 模拟用户浏览视频
    for video in random.sample(list(loadData.videoManager.videos.values()), 100):
        tracker.addVideo(video)

    # 获取当前用户兴趣标签
    interestTags = tracker.getCurrentInterests(top_k=5)

    # 推荐器实例化
    recommender = TwoPointerRecommender(loadData.userManager, loadData.videoManager, 0.3)

    for i in recommender.recommend(interestTags, 10):
        print(i)


if __name__ == '__main__':
    main()
