"""
    任务4-1 快速排序算法
"""


def getDatas() -> list:
    datas = []

    with open("data.csv", mode="r", encoding="utf-8") as f:
        # ['title', 'country', 'author', 'score', 'views', 'price']
        f.readline()  # 先读取头一行列名
        for row in f.readlines():
            datas.append(row.strip().split(","))

    return datas


# 分区函数（降序排序）
def partition(datas: list, low: int, high: int) -> int:
    # 选择基准元素（最左侧元素）
    pivotIndex = low
    pivotScore = float(datas[pivotIndex][3])  # 获取评分并转换为浮点数

    # 将基准元素移到最右侧
    datas[pivotIndex], datas[high] = datas[high], datas[pivotIndex]

    # 分区操作
    i = low - 1  # 指向小于基准的分区的最后一个元素
    for j in range(low, high):
        # 比较评分（转换为浮点数）
        if float(datas[j][3]) >= pivotScore:  # 降序排序，大于等于基准的放在左侧
            i += 1
            datas[i], datas[j] = datas[j], datas[i]

    # 将基准元素移回正确位置
    datas[i + 1], datas[high] = datas[high], datas[i + 1]
    return i + 1


# 快速排序主函数
def quickSort(datas, low, high):
    if low < high:
        # 获取分区点
        pivot = partition(datas, low, high)
        # 递归排序左子表
        quickSort(datas, low, pivot - 1)
        # 递归排序右子表
        quickSort(datas, pivot + 1, high)


def getScoreRank(datas: list) -> list:
    # 按书籍评分快速排序（降序）
    # 注意：这里排序整个列表（索引0到len-1）
    quickSort(datas, 0, len(datas) - 1)
    return datas


def forEach(datas: list):
    for data in datas:
        print(data)


if __name__ == '__main__':
    # 获取书籍数据
    bookDatas = getDatas()

    # 按评分降序排序
    sortedBooks = getScoreRank(bookDatas)
    print("======= 查看评分前10的书籍 =======")
    forEach(sortedBooks[:10])
