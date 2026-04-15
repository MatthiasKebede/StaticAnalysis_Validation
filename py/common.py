import math

from statistics import geometric_mean

def remove_invalid_nums(numbers): 
    nums = []
    for num in numbers:
        if num != '-':
            nums.append(num)
    return nums

def geometric_mean(numbers, round_bit = 2):
    nums = remove_invalid_nums(numbers)
    if not nums or any(x <= 0 for x in nums):
        print(f"All elements must be positive numbers for geometric mean calculation: {numbers}")
        # exit(0)

    product = math.prod(nums)

    n = len(nums)
    x = product ** (1 / n)
    return round(x, round_bit)



def arithmetic_mean(numbers, round_bit = 2):
    nums = remove_invalid_nums(numbers)
    x = sum(nums) / len(nums)
    return round(x, round_bit)


# 常量定义
KEY_CLASSES = "classes"
KEY_REACH_APP_METHODS = "reach-methods"
KEY_NODES = "Nodes"
KEY_EDGES = "Edges"
KEY_NODERed = "NodeRed"
KEY_EDGERed = "EdgeRed"
KEY_SRCS = "Srcs"
KEY_SNKS = "snks"
KEY_CHECKS = "Checks"
KEY_STATS = "stats"
KEY_TIME = "Time"
KEY_MEM = "Mem"
KEY_AVG_TIME = "Avg_Time"
KEY_AVG_MEM = "Avg_Mem"
KEY_SUM = "SumEdges"
KEY_CEDGE_PORTIONS = "CEdgePortions"


constant_labels = [KEY_NODES, KEY_EDGES, KEY_NODERed, KEY_NODERed, KEY_SRCS, KEY_SNKS,
                   KEY_SRCS, KEY_SNKS, KEY_SUM, KEY_CHECKS]
variant_labels = [KEY_TIME, KEY_MEM]


def format_number(num):
    return f"{num:,.2f}"