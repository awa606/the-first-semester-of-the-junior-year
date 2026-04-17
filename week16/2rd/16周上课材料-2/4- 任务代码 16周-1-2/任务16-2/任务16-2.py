"""
    任务14-2: 基于布隆过滤器实现用户推荐列表过滤
"""

from dataManager import *
from bloomFilter import BloomFilter


class VideoRecommendationFilter:
    """视频推荐过滤器 - 使用布隆过滤器进行去重和黑名单过滤"""

    def __init__(self, expectedVideos: int = 10000, expectedAuthors: int = 1000):
        # 已推荐视频过滤器
        self.recommendedFilter = BloomFilter(expectedVideos, 3)
        # 黑名单作者过滤器
        self.blacklistFilter = BloomFilter(expectedAuthors, 5)
        # 敏感词过滤器
        self.sensitiveWordsFilter = BloomFilter(1000, 4)

        # 初始化敏感词列表
        self.__initSensitiveWords()

    def __initSensitiveWords(self):
        """初始化敏感词列表"""
        sensitiveWords = [
            '暴力', '色情', '赌博', '毒品', '政治敏感', '谣言', '诈骗',
            '违法', '违规', '不当', '低俗', '恶俗', '垃圾', '广告',
            '瓜子二手车', '陌陌', '环青海湖国际公路自行车赛'
        ]
        for word in sensitiveWords:
            self.sensitiveWordsFilter.add(word)

    def addRecommendedVideo(self, videoId: str):
        """标记视频为已推荐"""
        self.recommendedFilter.add(videoId)

    def addBlacklistAuthor(self, authorUid: str):
        """添加作者到黑名单"""
        self.blacklistFilter.add(authorUid)

    def isVideoRecommended(self, videoId: str) -> bool:
        """检查视频是否已被推荐过"""
        return self.recommendedFilter.contains(videoId)

    def isAuthorBlacklisted(self, authorUid: str) -> bool:
        """检查作者是否在黑名单中"""
        return self.blacklistFilter.contains(authorUid)

    def containsSensitiveWords(self, text: str) -> bool:
        """检查文本是否包含敏感词"""
        words = text.split()
        for word in words:
            if self.sensitiveWordsFilter.contains(word):
                return True
        return False

    def filterVideo(self, video: Video) -> dict:
        """过滤视频，返回过滤结果"""
        result = {
            'videoId': video.videoId,
            'authorUid': video.authorUid,
            'passed': True,
            'reasons': []
        }

        # 检查是否已推荐过
        if self.isVideoRecommended(video.videoId):
            result['passed'] = False
            result['reasons'].append('视频已推荐过')

        # 检查作者是否在黑名单中
        if self.isAuthorBlacklisted(video.authorUid):
            result['passed'] = False
            result['reasons'].append('作者在黑名单中')

        # 检查描述是否包含敏感词
        if self.containsSensitiveWords(video.desc):
            result['passed'] = False
            result['reasons'].append('描述包含敏感词')

        # 检查标签是否包含敏感词
        for tag in video.tags:
            if self.containsSensitiveWords(tag):
                result['passed'] = False
                result['reasons'].append(f'标签包含敏感词: {tag}')
                break

        return result


def main():
    """主函数 - 演示布隆过滤器的应用"""
    print("=== 任务14-2: 通过布隆过滤器进行高频推荐去重与黑名单过滤 ===")

    # 加载数据
    loadData = LoadData("./data.csv")
    videos = list(loadData.videoManager.videos.values())[:100]

    # 初始化过滤器
    filterSystem = VideoRecommendationFilter()

    # 模拟：添加一些黑名单作者（可选）
    blacklist_authors = ['3553264941698696', '3320985454909827']
    for author in blacklist_authors:
        filterSystem.addBlacklistAuthor(author)

    # 模拟：添加一些已推荐视频（可选）
    recommended_ids = ['7494529587595054348', '7460159965420916008']
    for vid in recommended_ids:
        filterSystem.addRecommendedVideo(vid)

    # 推荐视频
    recommendedVideos = []
    for video in videos:
        result = filterSystem.filterVideo(video)
        if result['passed']:
            filterSystem.addRecommendedVideo(video.videoId)  # 标记为推荐，避免重复推荐
            recommendedVideos.append(video)
        if len(recommendedVideos) >= 15:
            break

    # 输出推荐结果
    print(f"共推荐 {len(recommendedVideos)} 个视频：")
    for idx, video in enumerate(recommendedVideos, 1):
        print(f"{idx}. 视频ID: {video.videoId} | 作者: {video.authorUid} | 标签: {video.tags} | 描述: {video.desc}")


if __name__ == '__main__':
    main()
