"""
    任务4-3 哈希表概念
"""


def getDatas() -> list:
    datas = []

    with open("data.csv", mode="r", encoding="utf-8") as f:
        # ['title', 'country', 'author', 'score', 'views', 'price']
        f.readline()  # 先读取头一行列名
        for row in f.readlines():
            datas.append(row.strip().split(","))

    return datas


# 将数组转为字典
def getDatasDict(datas: list) -> dict:
    datasDict = dict()
    for data in datas:
        datasDict[data[0]] = data
    return datasDict


if __name__ == '__main__':
    # 获取书籍数据
    bookDatas = getDatas()
    bookDatasDict = getDatasDict(bookDatas)

    print(bookDatasDict["童年"])
    print(bookDatasDict["百年孤独"])
