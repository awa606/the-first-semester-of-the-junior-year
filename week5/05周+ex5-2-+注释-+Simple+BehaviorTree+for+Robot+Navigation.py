# -*- coding: utf-8 -*-
"""
Created on Wed Aug 22 18:40:59 2025

@author: Administrator
"""

# Simple Behavior Tree for Robot Navigation using Child-Sibling Representation
# This demonstrates how tree structures enable modular AI decision-making in robotics.
# Core: Root decides high-level action; children handle subtasks like battery check or obstacle avoidance.
# Extensible: Add new nodes by subclassing BehaviorNode; siblings allow parallel options.
# =============================================================================
# 
# 1、AI 基础中的树表示法
# 树数据结构如双亲、孩子和孩子兄弟表示法构成了许多 AI 算法的支柱，通过支持分层决策和复杂关系的有效组织。
# 这些结构在人工智能中至关重要，用于建模顺序选择、知识层次和任务分解，使其直接适用于简单的 AI 系统。
# 例如，在机器学习中，树支撑决策树用于预测建模，而在机器人学中，它们支持行为树用于自主控制，从而将抽象数据结构桥接到像机器人导航这样的实际应用。​
# 
# 2、简单 AI 的应用：
# 双亲表示法在追踪祖先关系的关键场景中表现出色，例如在 AI 知识图中跟踪规则-based系统的依赖关系，允许快速的父节点查找，时间复杂度为 O(1)，适用于推理任务。
# 孩子表示法适合 AI 规划，其中孩子代表从状态出发的可能动作，便于在游戏 AI 等简单搜索算法中进行广度优先探索。
# 孩子兄弟表示法模仿二叉树，这特别适用于 AI 决策过程，因为它允许将多孩子节点视为兄弟链，从而简化机器学习库中决策树的实现。
# 最近的进展，如事件驱动的行为树，通过引入反馈循环增强了这些结构，提高了动态环境中如实时机器人控制的可扩展性。​
# 
# 通过将这些与基本 AI 概念结合，可以看到树不仅仅是抽象练习，而是智能代理的工具——例如，使用孩子兄弟树表示模拟环境中简单 AI 代理的决策流。
# 
# 3、在机器人学应用
# 在机器人学中，树表示法启用分层规划，其中根节点可能代表高级目标如“导航到目标”，孩子节点将其分解为子任务，
# 如“检测障碍”和“调整路径”。行为树基于类似孩子兄弟的结构，被广泛用于机器人控制系统，允许模块化组合行为如巡逻或物体操纵，而无需刚性状态机。
# 对于简单 AI，考虑一个机器人吸尘器：使用双亲-孩子链接的决策树可以基于传感器数据决定动作（例如，“如果检测到污垢，则清洁区域”），
# 使机器人的逻辑易于解释和调试。在机器学习中，分层树支持分类任务，如将机器人传感器输入分类为动作，在自动驾驶车辆中应用广泛，其中树建模从感知到执行的分层决策。
# 这种集成通过展示树算法如何驱动游戏或无人机等真实世界机器人来激发兴趣，其中模块化有效处理不确定性。​
# 
# 提出问题：孩子表示法如何帮助机器人优先考虑兄弟节点（备选路径）？当一条路径因障碍失败时
# 
# 代码示范：用于机器人导航的简单行为树
# 为了说明，这里是一个完整的、可运行的 Python 实现，使用孩子、兄弟表示法的基本行为树，面向对象设计以便扩展。
# 这个例子模拟一个简单 AI 机器人决定导航动作：检查电池、扫描障碍，并在安全时移动——模仿机器人控制层次。
# 代码使用节点类，允许轻松添加新行为，并包括带反馈的执行逻辑。
# =============================================================================



class BehaviorNode:
    """
    Base class for behavior tree nodes, following OOP principles.
    Represents a task in the robot's AI, with child (firstchild) for subtasks and sibling (nextsibling) for alternatives.
    """
    def __init__(self, name):
        self.name = name  # Node's action or decision name
        self.firstchild = None  # Pointer to first child node (subtask)
        self.nextsibling = None  # Pointer to next sibling node (alternative)
    
    def add_child(self, child_node):
        """Add a child to this node for hierarchical decomposition."""
        if self.firstchild is None:
            self.firstchild = child_node
        else:
            current = self.firstchild
            while current.nextsibling:
                current = current.nextsibling
            current.nextsibling = child_node
    
    def execute(self):
        """
        Execute the node's behavior. Returns 'success', 'failure', or 'running' for AI feedback.
        Override in subclasses for specific robot actions.
        """
        raise NotImplementedError("Subclasses must implement execute()")

class CheckBattery(BehaviorNode):
    """Leaf node: Checks if robot battery is sufficient (>20%). Simulates sensor input."""
    def execute(self):
        battery_level = 25  # Simulated value; in real robot, read from sensor
        if battery_level > 20:
            print(f"{self.name}: Battery OK ({battery_level}%)")
            return 'success'
        else:
            print(f"{self.name}: Low battery! Charge needed.")
            return 'failure'

class ScanObstacles(BehaviorNode):
    """Leaf node: Scans for obstacles. Assumes success if no obstacles detected."""
    def execute(self):
        obstacles_detected = False  # Simulated; integrate with robot's LIDAR/camera
        if not obstacles_detected:
            print(f"{self.name}: Path clear.")
            return 'success'
        else:
            print(f"{self.name}: Obstacle detected! Reroute.")
            return 'failure'

class MoveForward(BehaviorNode):
    """Leaf node: Executes movement if conditions met."""
    def execute(self):
        print(f"{self.name}: Moving forward.")
        return 'success'  # In practice, this could be 'running' during motion

class SequenceNode(BehaviorNode):
    """
    Composite node: Executes children in order (like child representation for sequential tasks).
    Succeeds if all children succeed; fails on first failure.
    """
    def execute(self):
        current = self.firstchild
        while current:
            result = current.execute()
            if result != 'success':
                return result  # Fail fast
            current = current.nextsibling
        return 'success'

class SelectorNode(BehaviorNode):
    """
    Composite node: Tries siblings as alternatives (like child-sibling for fallback behaviors).
    Succeeds if any sibling succeeds; fails if all fail.
    """
    def execute(self):
        current = self.firstchild
        while current:
            result = current.execute()
            if result == 'success':
                return 'success'
            current = current.nextsibling
        return 'failure'

# Main: Build and run the behavior tree for robot navigation
def build_navigation_tree():
    """Constructs the tree: Root (Selector) tries safe navigation sequence or fallback."""
    root = SelectorNode("NavigateRoot")  # Root: Try main path or alternative
    
    # Main sequence: Check battery -> Scan -> Move
    seq = SequenceNode("SafePath")
    seq.add_child(CheckBattery("CheckBattery"))
    seq.add_child(ScanObstacles("ScanObstacles"))
    seq.add_child(MoveForward("MoveForward"))
    
    # Fallback sibling: Just check battery (simplified emergency move)
    fallback = SequenceNode("EmergencyMove")
    fallback.add_child(CheckBattery("CheckBattery"))
    fallback.add_child(MoveForward("MoveForward"))  # Skip scan in emergency
    
    root.add_child(seq)  # Add main sequence as first child
    root.firstchild.nextsibling = fallback  # Add fallback as sibling
    
    return root

def run_tree(root):
    """Executes the tree, printing the decision flow to visualize AI logic."""
    print("Executing Robot Navigation Behavior Tree:")
    result = root.execute()
    print(f"Overall result: {result}")

# Run the demonstration
if __name__ == "__main__":
    tree = build_navigation_tree()
    run_tree(tree)
