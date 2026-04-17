# -*- coding: utf-8 -*-
"""
Created on Mon Dec  8 15:28:18 2025

@author: Administrator
"""

# =============================================================================
# 分三阶段实现：
# 
# 1、扩展数据结构，为视频类添加综合热度属性和标签相似度方法，为用户类增加兴趣标签集合及管理方法；
# 
# 2、实现贪心推荐器类，通过α参数调控推荐策略，计算每个视频的兴趣匹配度和归一化热度，按公式生成贪心得分；
# 
# 3、对所有视频按得分排序并返回结果，测试阶段需创建测试用户并手动添加兴趣标签，验证不同α值下推荐结果的合理性。

# =============================================================================

# =============================================================================
# 
# 
# 算法核心功能解析：
# 
# 它试图解决推荐系统中的“相关性”与“流行度”平衡问题：
# 
# 相关性（Interest）：通过标签相似度（Jaccard系数）计算视频是否符合用户口味。
# 
# 流行度（Popularity）：通过热度得分（Engagement Score）判断视频是否大众喜爱。
# 
# 贪心策略（Greedy）：通过参数 alpha 线性加权，计算每个视频的当前最优得分，并取 Top-K。不考虑长远序列影响，只关注当前单一物品的价值最大化。
# 
# 
# =============================================================================

import pathlib

# --- 模拟基础类 ( 数据结构增强) ---

class User:
    """ 用户类：扩展了兴趣标签管理功能 """
    def __init__(self, uid, name):
        self.uid = uid
        self.name = name
        # 需求1.3: User类扩展兴趣标签管理功能 (likeTags集合)
        self.likeTags = set()

    def addLikeTag(self, tag):
        """ 需求1.3: addLikeTag()方法 """
        self.likeTags.add(tag)

    def __repr__(self):
        return f"User(id={self.uid}, tags={self.likeTags})"

class Video:
    """ 视频类：增加了综合参与度和相似度计算 """
    def __init__(self, vid, title, author, tags, likes, views):
        self.vid = vid
        self.normalText = title
        self.authorNickName = author
        self.tags = set(tags) if isinstance(tags, list) else tags
        
        # 需求1.1: 为Video类增加综合参与度计算属性
        # 简单模拟：热度 = 点赞 * 0.7 + 播放 * 0.3 (实际逻辑可能更复杂)
        self.engagementScore = likes * 0.7 + views * 0.3

    def similarity(self, userTags):
        """
        需求1.2: 新增标签相似度计算方法 (基于Jaccard系数)
        公式: (视频标签 ∩ 用户标签) / (视频标签 ∪ 用户标签)
        """
        if not userTags or not self.tags:
            return 0.0
        
        intersection = len(self.tags & userTags) # 交集数量
        union = len(self.tags | userTags)        # 并集数量
        
        return intersection / union if union > 0 else 0.0

    def __repr__(self):
        return f"Video({self.normalText}, tags={self.tags}, score={self.engagementScore})"

# --- 模拟数据管理器 ---

# =============================================================================
# 
# 通用格式说明
# Video(ID, 标题, 作者, [标签列表], 点赞数, 播放量)
# 
# 标签列表 (tags)：用于计算内容相似度（Interest）。如果和用户的兴趣标签重合越多，得分越高。
# 
# 点赞/播放 (likes/views)：用于计算热度得分（Engagement）。数值越高，代表越流行。
# 
# =============================================================================


class MockDataManager:
    def __init__(self):
        # 构造一些测试视频数据
        self.videos = {
            1: Video(1, "乌克兰局势深度解析", "军事通", ["俄乌冲突", "战争", "军事"], 1000, 50000),   # 高热度+高匹配
            2: Video(2, "2024基辅前线实录", "战地记者", ["俄乌战场", "纪录片"], 800, 30000),         # 中热度+高匹配
            3: Video(3, "全球最美海岛Top10", "旅行家", ["旅游", "风景"], 5000, 200000),             # 超高热度+不匹配
            4: Video(4, "Python编程入门", "码农", ["科技", "编程"], 200, 5000),                     # 低热度+不匹配
            5: Video(5, "现代坦克大战", "军迷", ["战争", "武器"], 300, 8000),                       # 低热度+中匹配
        }
        
# =============================================================================
#         
# 这组数据是一个精心设计的“测试集”，覆盖了推荐系统中最典型的四类内容：
# 
# 既对口又火（必须推）
# 
# 对口但不火（个性化推）
# 
# 不对口但火（热门推）
# 
# 不对口也不火（垃圾内容）
# 
#  
# =============================================================================

# --- 核心推荐器实现 (对应任务要求2 & 3) ---

class Recommender:
    """ 基础推荐器父类 """
    def __init__(self, userManager, videoManager):
        self.userManager = userManager
        self.videoManager = videoManager

class GreedyRecommender(Recommender):
    def __init__(self, userManager, videoManager, alpha=0.6):
        """
        初始化推荐器
        :param alpha: 兴趣匹配权重 (0-1)
                      需求3: 动态调控推荐策略 (α=0.3侧重热门, α=0.9侧重个性化)
        """
        super().__init__(userManager, videoManager)
        self.alpha = alpha

    def recommend(self, user: User, limit: int) -> list:
        """
        需求2: 基于贪心算法的推荐实现
        逻辑: 遍历 -> 计算贪心得分 -> 排序 -> TopK
        """
        scoredVideos = []
        # 获取所有候选视频 (实际系统中可能需要预筛选)
        allVideos = list(self.videoManager.videos.values())

        if not allVideos:
            return []

        # 预计算：获取最大热度用于归一化
        # 归一化的目的是让 热度(0-10000+) 和 相似度(0-1) 在同一个量级上计算
        maxEngagement = max(v.engagementScore for v in allVideos)
        if maxEngagement == 0: maxEngagement = 1.0

        for video_ in allVideos:
            # Step 1: 计算内容相关性 (Content-based)
            # 对应需求1: 调用 video.similarity() Jaccard算法
            similarity = video_.similarity(user.likeTags)

            # Step 2: 计算社会化热度 (Social-proof)
            # 对应需求2: (1-α) × 归一化热度
            normalizedEngagement = video_.engagementScore / maxEngagement

            # Step 3: 计算贪心得分 (Greedy Selection Score)
            # 对应需求2: 公式 = α * 相似度 + (1-α) * 热度
            greedyScore = (self.alpha * similarity +
                           (1 - self.alpha) * normalizedEngagement)

            scoredVideos.append((video_, greedyScore))

        # Step 4: 贪心选择 (Greedy Choice)
        # 对应需求2: 降序排序并返回Top-K
        # 这一步体现了“贪心”：我们总是优先选择当前综合得分最高的物品
        scoredVideos.sort(key=lambda x: x[1], reverse=True)

        # 返回纯视频对象列表
        return [video_ for video_, _ in scoredVideos[:limit]]


# --- 需求3: 系统整合验证 ---
if __name__ == '__main__':
    # 0. 准备数据
    dataManager = MockDataManager()
    
    # 1. 设置测试用户与兴趣
    testUser = User(101, "张三")
    # 模拟用户添加了“军事历史”相关标签
    testUser.addLikeTag("俄乌冲突")
    testUser.addLikeTag("战争")
    print(f"当前用户状态: {testUser}")

    print("-" * 50)
    
    # 2. 场景A: alpha=0.9 (侧重个性化/精准推荐)
    # 预期：即使热度没那么高，只要标签匹配（如“俄乌战场”），排名也会靠前
    print("【场景A】侧重个性化 (alpha=0.9):")
    rec_personalized = GreedyRecommender(None, dataManager, alpha=0.9)
    results_p = rec_personalized.recommend(testUser, 3)
    
    for i, v in enumerate(results_p, 1):
        
        # 打印详细信息以验证算法逻辑
        sim = v.similarity(testUser.likeTags)
        print(f"{i}. {v.normalText} | 匹配度:{sim:.2f} | 热度分:{v.engagementScore}")

    print("-" * 50)

    # 3. 场景B: alpha=0.3 (侧重热门/广泛推荐)
    # 预期：完全不相关的“全球最美海岛”因为热度极高，可能会挤进前列
    print("【场景B】侧重热门内容 (alpha=0.3):")
    rec_hot = GreedyRecommender(None, dataManager, alpha=0.3)
    results_h = rec_hot.recommend(testUser, 3)
    
    for i, v in enumerate(results_h, 1):
        sim = v.similarity(testUser.likeTags)
        print(f"{i}. {v.normalText} | 匹配度:{sim:.2f} | 热度分:{v.engagementScore}")
        
        
        
# =============================================================================
# 
# 
# Jaccard 相似度 (重要)：
# 
# 在 Video 类中实现了 similarity 方法。
# 
# 逻辑：交集 / 并集。这是文本/标签推荐中最经典的算法，完全符合任务描述。
# 
# 归一化处理：
# 
# 在 recommend 方法中，保留了 maxEngagement 的计算。这是必须的，因为 similarity 是 0 到 1 之间的小数，而 engagementScore 可能是几千几万。如果不除以最大值（归一化），热度通过数值优势会完全“淹没”兴趣匹配度，导致 $\alpha$ 参数失效。
# 
# 验证场景：
# 
# 在 main 函数中，特意设计了对比实验（$\alpha=0.9$ vs $\alpha=0.3$），直接对应任务书中的“验证不同 $\alpha$ 值下推荐效果”。
# 
# $\alpha=0.9$ 时，你会看到匹配标签的“军事视频”排第一。
# 
# $\alpha=0.3$ 时，你会看到虽然不匹配但极火的“海岛视频”可能排到了前面。
# =============================================================================
