"""
    推荐系统基类实现
"""

import random
from typing import Optional
from dataManager import *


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


if __name__ == '__main__':
    loadData = LoadData("./data.csv")

    # 获取测试用户
    testUser = User(2, "李四")
    print(f"测试用户: {testUser}")

    # 模拟播放100个视频
    for video in random.sample(list(loadData.videoManager.videos.values()), 100):
        # print("播放: ", video.normalText, video.tags)
        testUser.watchedVideo(video)

    print("兴趣标签: ", testUser.getInterestTags(5))

    # 创建贪心推荐器
    greedyRec = GreedyRecommender(loadData.userManager, loadData.videoManager, alpha=0.6)

    # 生成推荐
    recommendedVideos = greedyRec.recommend(testUser, 100)

    print("\n贪心算法推荐结果:")
    for i, video in enumerate(recommendedVideos, 1):
        print(f"{i}. {video.normalText[:30]} | 作者: {video.authorNickName} | "
              f"标签: {video.tags[:2]} | 热度: {video.engagementScore:.1f}")
