"""
    用户-视频索引系统实现
"""
import csv
from myDataStruct import HashTable


class Video:
    def __init__(self, videoId, desc, tags, normalText, diggCount, commentCount, collectCount, transmitCount,
                 authorNickName, authorUid, shareUrl):
        self.videoId = videoId  # 视频唯一ID
        self.desc = desc  # 视频描述文本
        self.tags = tags  # 提取的标签列表(包含#的标签)
        self.normalText = normalText  # 去除标签后的普通文本
        self.diggCount = diggCount  # 点赞数
        self.commentCount = commentCount  # 评论数
        self.collectCount = collectCount  # 收藏数
        self.transmitCount = transmitCount  # 转发数
        self.authorNickName = authorNickName  # 作者昵称
        self.authorUid = authorUid  # 作者UID
        self.shareUrl = shareUrl  # 视频分享链接

    @property
    def engagementScore(self):
        """ 计算视频的综合参与度得分（贪心算法的价值函数） """
        weights = {
            'digg': 0.4,
            'comment': 0.3,
            'collect': 0.2,
            'transmit': 0.1
        }
        return (weights['digg'] * int(self.diggCount) +
                weights['comment'] * int(self.commentCount) +
                weights['collect'] * int(self.collectCount) +
                weights['transmit'] * int(self.transmitCount))

    def similarity(self, tags: list) -> float:
        """计算视频标签与目标标签的相似度（Jaccard 相似度）"""
        videoTags = set(self.tags)
        targetTags = set(tags)
        if not videoTags or not targetTags:
            return 0.0
        return len(videoTags & targetTags) / len(videoTags | targetTags)

    def __str__(self):
        return f"ID:{self.videoId},desc:{self.desc}..."


class User:
    def __init__(self, authorUid, authorNickName):
        self.__videos = []  # 用户发布视频
        self.__interestTags = {}  # 新增：用户兴趣标签（动态计算）
        self.authorUid = authorUid  # 用户唯一ID
        self.authorNickName = authorNickName  # 用户昵称

    def getInterestTags(self, limit: int = 10) -> set:
        # 限制标签数量
        if len(self.__interestTags) > limit:
            # 保留权重最高的limit个标签
            sortedTags = sorted(self.__interestTags.items(), key=lambda x: x[1], reverse=True)[:limit]
            return set(dict(sortedTags).keys())
        else:
            return set(self.__interestTags.keys())

    def addVideo(self, video: Video):
        self.__videos.append(video)

    def getVideo(self) -> list:
        return self.__videos

    def watchedVideo(self, video: Video):
        """记录用户观看视频"""
        # 更新兴趣模型
        self.updateInterestModel(video)

    def updateInterestModel(self, video: Video):
        """根据用户行为更新兴趣模型"""
        # 更新标签权重
        for tag in video.tags:
            self.__interestTags[tag] = self.__interestTags.get(tag, 0) + 1

    def __str__(self):
        return f"ID:{self.authorUid},NickName:{self.authorNickName},videoCount:{len(self.getVideo())}"


class UserManager:
    def __init__(self):
        self.users = HashTable(2 ** 8)

    def addUser(self, user: User):
        self.users.set(user.authorUid, user)

    def getUser(self, userId) -> User:
        return self.users.get(userId)  # 快速检索用户

    def count(self):
        return self.users.count


class VideoManager:
    def __init__(self):
        self.videos = HashTable(2 ** 10)

    def addVideo(self, video: Video):
        self.videos.set(video.videoId, video)

    def getVideo(self, videoId) -> Video:
        return self.videos.get(videoId)  # 快速检索视频

    def count(self):
        return self.videos.count


class LoadData:
    userManager = UserManager()
    videoManager = VideoManager()

    def __init__(self, videoFilePath: str):
        self.__getManagerDatas(videoFilePath)

    def __getManagerDatas(self, videoFilePath):
        if self.videoManager.count() != 0 and self.userManager.count() != 0:
            return
        f = open(videoFilePath, "r", encoding="utf-8-sig")
        content = csv.reader(f)
        for data in list(content)[1:]:
            videoIdTemp = data[0]
            descTemp = data[1]
            tagsTemp = eval(data[2])
            normalTextTemp = data[3]
            diggCountTemp = data[4]
            commentCountTemp = data[5]
            collectCountTemp = data[6]
            transmitCountTemp = data[7]
            authorNickNameTemp = data[8]
            authorUidTemp = data[9]
            shareUrlTemp = data[10]

            videoTemp = Video(videoIdTemp, descTemp, tagsTemp, normalTextTemp, diggCountTemp,
                              commentCountTemp, collectCountTemp, transmitCountTemp,
                              authorNickNameTemp, authorUidTemp, shareUrlTemp)

            self.videoManager.addVideo(videoTemp)

            try:
                userTemp = self.userManager.getUser(authorUidTemp)
                userTemp.addVideo(videoTemp)
            except KeyError:
                userTemp = User(authorUidTemp, authorNickNameTemp)
                self.userManager.addUser(userTemp)
                userTemp.addVideo(videoTemp)
        f.close()

    def clusterVideosBySimilarity(self, limit=3000, minSimilarity=0.3):
        """
        按视频之间的标签相似度将视频聚类排序
        :param limit: 限制读取数量,可根据电脑性能调节
        :param minSimilarity: 相似度阈值，低于此视为无关
        :return: 排好序的视频列表
        """
        unvisited = set(list(self.videoManager.videos.values())[:limit])
        clustered = []

        while unvisited:
            current = unvisited.pop()
            currentGroup = [current]
            currentTags = current.tags

            similarVideos = []
            for v in list(unvisited):
                sim = v.similarity(currentTags)
                if sim >= minSimilarity:
                    similarVideos.append((v, sim))

            # 按相似度排序后加入当前组
            similarVideos.sort(key=lambda x: -x[1])
            for v, _ in similarVideos:
                currentGroup.append(v)
                unvisited.remove(v)

            clustered.append(currentGroup)

        # 扁平化为一个排序视频列表
        sortedVideos = [v for group in clustered for v in group]
        return sortedVideos


if __name__ == '__main__':
    ld = LoadData("./data.csv")
    print(ld.videoManager.count())
