""" 分析作品最多的标签 """

from dataManager import LoadData
from collections import Counter


def main():
    # 加载数据
    loadData = LoadData("./data.csv")
    videos = list(loadData.videoManager.videos.values())[:]

    # 统计标签数
    tagCount = Counter()

    for video in videos:
        tagCount.update(video.tags)

    # 获取前n名
    top_tags = tagCount.most_common(20)

    print("=== 最常见的前20个标签 ===")
    for rank, (tag, count) in enumerate(top_tags, 1):
        print(f"{rank:3}. 标签: {tag}，出现次数: {count}")


if __name__ == '__main__':
    main()
