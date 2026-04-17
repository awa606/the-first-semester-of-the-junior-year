# -*- coding: utf-8 -*-
"""
Created on Wed Dec 24 16:54:47 2025

@author: Administrator
"""

from collections import deque, Counter

class UserInterestTracker:
    """用户兴趣跟踪器：通过滑动窗口维护兴趣分布"""
    
    def __init__(self, window_size=10):
        self.window_size = window_size
        self.recent_videos = deque()  # 固定大小的滑动窗口
        self.tag_counts = Counter()   # 关键词频次统计 (Hash Map)

    def add_video(self, video_tags):
        """添加新观看视频并更新兴趣分布"""
        if len(self.recent_videos) >= self.window_size:
            # 窗口满时，移除最旧视频及其标签
            old_tags = self.recent_videos.popleft()
            self.tag_counts.subtract(old_tags)
        
        # 加入新视频
        self.recent_videos.append(video_tags)
        self.tag_counts.update(video_tags)

    def get_top_interests(self, top_n=3):
        """获取当前用户最感兴趣的N个标签"""
        # 过滤掉计数小于等于0的标签
        relevant_tags = {k: v for k, v in self.tag_counts.items() if v > 0}
        return [tag for tag, count in Counter(relevant_tags).most_common(top_n)]

class VideoRecommender:
    """推荐引擎：利用双指针寻找最长匹配序列"""

    @staticmethod
    def find_longest_match(video_sequence, user_interests, threshold=0.5):
        """
        基于双指针的变长滑动窗口算法
        寻找视频标签与用户兴趣相似度 > threshold 的最长连续子序列
        """
        left = 0
        max_len = 0
        best_range = (0, 0)
        user_interest_set = set(user_interests)

        for right in range(len(video_sequence)):
            # 1. 扩展右边界：计算当前视频与兴趣的相似度
            current_video_tags = set(video_sequence[right])
            # 简单相似度计算：交集大小 / 视频标签总数
            similarity = len(current_video_tags & user_interest_set) / max(1, len(current_video_tags))
            
            # 2. 如果不满足阈值，则收缩左边界
            # 注意：在本项目场景中，若要求"连续"且"全部满足"，则 similarity < threshold 时 left 应直接跳到 right + 1
            if similarity < threshold:
                left = right + 1
            else:
                # 3. 更新最大长度
                current_len = right - left + 1
                if current_len > max_len:
                    max_len = current_len
                    best_range = (left, right)

        return video_sequence[best_range[0] : best_range[1] + 1]

# --- 实际应用示例 ---
if __name__ == "__main__":
    # 模拟用户行为
    tracker = UserInterestTracker(window_size=5)
    tracker.add_video(["科技", "AI"])
    tracker.add_video(["科技", "机器人"])
    tracker.add_video(["数码", "AI"])
    
    current_interests = tracker.get_top_interests()
    print(f"当前兴趣画像: {current_interests}")

    # 模拟大规模待推荐视频流
    video_stream = [
        ["科技", "芯片"], ["AI", "算法"], ["数码", "手机"], # 相似度高
        ["娱乐", "明星"], ["美食", "烹饪"],              # 相似度低
        ["科技", "软件"], ["AI", "大模型"]               # 相似度高
    ]
    
    recommender = VideoRecommender()
    result = recommender.find_longest_match(video_stream, current_interests)
    print(f"推荐的最长连续视频序列: {result}")
