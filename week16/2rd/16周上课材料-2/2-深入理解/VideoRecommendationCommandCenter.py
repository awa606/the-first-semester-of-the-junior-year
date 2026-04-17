# -*- coding: utf-8 -*-
"""
Created on Thu Dec 25 12:16:12 2025

@author: Administrator
"""

import hashlib

class BloomFilter:
    """
    底层布隆过滤器实现：用于极速、低内存消耗的成员检测。
    """
    def __init__(self, size=1000, hash_count=5):
        self.size = size
        self.hash_count = hash_count
        # 位阵列：使用 0/1 列表模拟，实际工业界会使用 bitarray 等位操作库
        self.bit_array = [0] * size

    def _get_hashes(self, item):
        """生成多个不同的哈希索引，对应位阵列中的位置"""
        indices = []
        for i in range(self.hash_count):
            # 使用 hashlib 确保哈希结果在不同环境下是一致的
            m = hashlib.md5(f"{item}-{i}".encode('utf-8')).hexdigest()
            indices.append(int(m, 16) % self.size)
        return indices

    def add(self, item):
        """记录该元素：将对应的多个位设为 1"""
        for index in self._get_hashes(item):
            self.bit_array[index] = 1

    def contains(self, item):
        """检查元素是否可能存在：只要有一个位是 0，就绝对没出现过"""
        for index in self._get_hashes(item):
            if self.bit_array[index] == 0:
                return False
        return True

class VideoRecommendationFilter:
    """
    视频推荐过滤器：整合多重布隆过滤器，保障推荐质量与合规。
    """
    def __init__(self):
        # 初始化三个特定用途的过滤器
        self.watched_filter = BloomFilter(size=5000, hash_count=7)    # 视频去重
        self.blacklist_filter = BloomFilter(size=1000, hash_count=5)  # 作者黑名单
        self.sensitive_filter = BloomFilter(size=2000, hash_count=6)  # 敏感词过滤

    def initialize_sensitive_words(self, words):
        """步骤2: 批量加载预定义敏感词"""
        for word in words:
            self.sensitive_filter.add(word)

    def add_watched_video(self, video_id):
        """步骤3a: 动态记录已推荐过的视频"""
        self.watched_filter.add(video_id)

    def add_blacklisted_author(self, author_id):
        """步骤3b: 动态封禁作者"""
        self.blacklist_filter.add(author_id)

    def filter_video(self, video):
        """
        步骤4: 多维度复合过滤方法。
        返回值: (是否通过, 原因)
        """
        # A. 去重检测
        if self.watched_filter.contains(video['id']):
            return False, "已推荐（重复）"

        # B. 作者黑名单检测
        if self.blacklist_filter.contains(video['author_id']):
            return False, "黑名单作者"

        # C. 敏感词检测（检查标题和标签）
        content_to_check = video['title'] + " " + " ".join(video['tags'])
        # 简单模拟：对内容进行分词检测
        words_in_video = content_to_check.lower().split()
        for word in words_in_video:
            if self.sensitive_filter.contains(word):
                return False, f"包含敏感内容: {word}"

        return True, "通过"

# --- 步骤 5: 模拟实际应用场景 ---
def main():
    # 1. 模拟海量原始视频池
    video_pool = [
        {"id": "V001", "author_id": "User_A", "title": "最新算法教学", "tags": ["科技", "编程"]},
        {"id": "V002", "author_id": "User_B", "title": "瓜子二手车 优惠券", "tags": ["生活", "二手车"]},
        {"id": "V003", "author_id": "BlackList_King", "title": "每日日常", "tags": ["Vlog"]},
        {"id": "V001", "author_id": "User_A", "title": "最新算法教学", "tags": ["科技"]}, # 重复视频
        {"id": "V004", "author_id": "User_C", "title": "陌陌 交友技巧", "tags": ["社交"]},
        {"id": "V005", "author_id": "User_D", "title": "深度学习入门", "tags": ["AI", "学术"]}
    ]

    # 2. 初始化过滤器并预置规则
    guard = VideoRecommendationFilter()
    guard.initialize_sensitive_words(["瓜子二手车", "陌陌", "博彩", "色情"])
    guard.add_blacklisted_author("BlackList_King")
    
    # 模拟历史：已经看过了 V000（不在池子里）
    guard.add_watched_video("V000")

    print(f"{'视频ID':<8} | {'推荐状态':<15} | {'判定理由'}")
    print("-" * 50)

    # 3. 循环对视频列表进行过滤
    final_recommendation = []
    for video in video_pool:
        is_passed, reason = guard.filter_video(video)
        
        if is_passed:
            # 标记为已推荐，防止下次重复
            guard.add_watched_video(video['id'])
            final_recommendation.append(video)
            print(f"{video['id']:<10} | \033[92m{'[允许推荐]':<12}\033[0m | {reason}")
        else:
            print(f"{video['id']:<10} | \033[91m{'[禁止推荐]':<12}\033[0m | {reason}")

    print("-" * 50)
    print(f"最终推送列表包含 {len(final_recommendation)} 条视频。")

if __name__ == "__main__":
    main()
