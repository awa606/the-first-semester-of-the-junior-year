"""
    任务14-1: 基于滑动窗口与双指针算法实现用户兴趣跟踪器
"""

import random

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


def recommendByUserInterestAndTwoPointers(userInterestTags: list, videoSequence: list, minSimilarity=0.3):
    """
    基于用户兴趣和双指针算法，在videoSequence中找到兴趣高度匹配的最长连续子序列（滑动窗口）
    :param userInterestTags: 用户兴趣标签
    :param videoSequence: 待推荐的视频序列（例如1000个视频）
    :param minSimilarity: 子序列中每个视频与兴趣的最小Jaccard相似度要求
    :return: 最优推荐子序列的视频ID和相似度统计
    """

    n = len(videoSequence)
    start = 0
    max_len = 0
    best_range = (0, 0)

    def isSimilar(video: Video) -> bool:
        sim = video.similarity(userInterestTags)
        return sim >= minSimilarity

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

    # 输出推荐结果
    print(f"--- 推荐区间：[{best_range[0]} ~ {best_range[1]}]，长度：{max_len} ---")
    recommended_videos = videoSequence[best_range[0]:best_range[1] + 1]
    for v in recommended_videos:
        print(f"视频ID: {v.videoId}, 标签: {v.tags}, 相似度: {v.similarity(userInterestTags):.2f}")

    return [v.videoId for v in recommended_videos]


def main():
    """主函数 - 演示滑动窗口与双指针算法"""
    print("=== 任务14-1: 滑动窗口与双指针算法 ===")

    # 加载数据
    loadData = LoadData("./data.csv")
    videos = loadData.clusterVideosBySimilarity()

    # 1. 用户兴趣跟踪器演示
    print("\n--- 1. 用户兴趣跟踪器演示 ---")
    print("正在模拟用户观看视频...")
    tracker = UserInterestTracker(windowSize=10)
    # 模拟用户浏览视频
    for video in random.sample(videos, 100):
        tracker.addVideo(video)
        # print(f"\n用户浏览视频 {video.videoId}")
        # print(f"窗口信息: {tracker.getWindowInfo()}")
        # interests = tracker.getCurrentInterests(top_k=3)
        # print(f"当前兴趣偏好: {interests}")
    interests = tracker.getCurrentInterests(top_k=5)
    print(f"用户当前兴趣偏好: {interests}")
    interestsTags = [tag for tag, _ in interests]

    # 2. 滑动窗口分析器演示
    print("\n--- 2. 滑动窗口分析器演示 ---")

    # 用双指针算法结合用户兴趣推荐
    recommendByUserInterestAndTwoPointers(interestsTags, videos, minSimilarity=0.3)


if __name__ == '__main__':
    main()
