# -*- coding: utf-8 -*-
"""
二叉树相关排序算法集合
包含：
  1. 二叉搜索树排序 (Tree Sort / BST Sort)
  2. 堆排序 (Heap Sort) - 基于完全二叉树(堆)
  3. 归并排序 (Merge Sort) - 基于分治二叉树思想
"""

from __future__ import annotations
from typing import List, Optional, Callable
import random
import time


# ============================================================
# 1. 二叉搜索树排序 (BST Sort / Tree Sort)
# ============================================================

class BSTNode:
    """二叉搜索树节点"""

    def __init__(self, value: int) -> None:
        self.value: int = value
        self.left: Optional["BSTNode"] = None
        self.right: Optional["BSTNode"] = None


class BinarySearchTree:
    """
    二叉搜索树实现（迭代版插入与遍历，避免递归深度超限）
    说明：本实现为「朴素 BST」，非平衡 BST。
          若输入为有序数据，树会退化为链表（时间 O(n^2)），
          但迭代实现仍可正确工作，不会 RecursionError。
    """

    def __init__(self) -> None:
        self.root: Optional[BSTNode] = None

    def insert(self, value: int) -> None:
        """迭代插入一个值（抗递归深度超限）"""
        if self.root is None:
            self.root = BSTNode(value)
            return
        current: BSTNode = self.root
        while True:
            if value < current.value:
                if current.left is None:
                    current.left = BSTNode(value)
                    return
                current = current.left
            else:
                # 重复值放到右子树，保持与原插入顺序一致的同值稳定特性
                if current.right is None:
                    current.right = BSTNode(value)
                    return
                current = current.right

    def in_order_traversal(self) -> List[int]:
        """迭代版中序遍历：得到升序序列"""
        result: List[int] = []
        stack: List[BSTNode] = []
        current = self.root
        while current is not None or stack:
            # 一路向左，沿途压栈
            while current is not None:
                stack.append(current)
                current = current.left
            # 弹出 -> 访问 -> 转向右子树
            current = stack.pop()
            result.append(current.value)
            current = current.right
        return result


def tree_sort(arr: List[int]) -> List[int]:
    """
    二叉搜索树排序 (Tree Sort)
    原理：将所有元素插入 BST，然后中序遍历得到有序序列。
    时间复杂度：
        平均 O(n log n)  —— 当树平衡时
        最坏 O(n^2)      —— 当原序列有序，退化为链表
    空间复杂度：O(n)
    """
    if len(arr) <= 1:
        return arr.copy()

    bst = BinarySearchTree()
    for val in arr:
        bst.insert(val)
    return bst.in_order_traversal()


# ============================================================
# 2. 堆排序 (Heap Sort) —— 基于完全二叉树
# ============================================================

def heap_sort(arr: List[int]) -> List[int]:
    """
    堆排序 (Heap Sort)
    原理：把数组看成一棵完全二叉树，构建最大堆，然后每次将堆顶与末尾交换并下沉调整。
    时间复杂度：O(n log n)  —— 最好、平均、最坏均为 O(n log n)
    空间复杂度：O(1)   —— 原地排序（此处返回副本，实际内部原地操作）
    不稳定排序
    """
    data = arr.copy()
    n = len(data)
    if n <= 1:
        return data

    # ---------- 1. 构建最大堆 ----------
    # 从最后一个非叶子节点开始下沉：索引 = n//2 - 1
    for i in range(n // 2 - 1, -1, -1):
        _sift_down(data, n, i)

    # ---------- 2. 逐步取出堆顶放到末尾 ----------
    for i in range(n - 1, 0, -1):
        # 交换堆顶（最大值）与当前未排序段的末尾
        data[0], data[i] = data[i], data[0]
        # 对长度为 i 的段重新下沉堆顶
        _sift_down(data, i, 0)

    return data


def _sift_down(heap: List[int], size: int, root: int) -> None:
    """
    将以 root 为根的子树调整为最大堆（下沉操作）
    parent = i  ->  left = 2*i+1, right = 2*i+2
    """
    largest = root
    left = 2 * root + 1
    right = 2 * root + 2

    if left < size and heap[left] > heap[largest]:
        largest = left
    if right < size and heap[right] > heap[largest]:
        largest = right

    if largest != root:
        heap[root], heap[largest] = heap[largest], heap[root]
        _sift_down(heap, size, largest)


def heap_sort_iterative(arr: List[int]) -> List[int]:
    """堆排序的迭代版本（避免递归栈溢出）"""
    data = arr.copy()
    n = len(data)
    if n <= 1:
        return data

    # 构建最大堆（迭代下沉）
    for i in range(n // 2 - 1, -1, -1):
        _sift_down_iterative(data, n, i)

    for i in range(n - 1, 0, -1):
        data[0], data[i] = data[i], data[0]
        _sift_down_iterative(data, i, 0)

    return data


def _sift_down_iterative(heap: List[int], size: int, root: int) -> None:
    while True:
        largest = root
        left = 2 * root + 1
        right = 2 * root + 2
        if left < size and heap[left] > heap[largest]:
            largest = left
        if right < size and heap[right] > heap[largest]:
            largest = right
        if largest == root:
            break
        heap[root], heap[largest] = heap[largest], heap[root]
        root = largest


# ============================================================
# 3. 归并排序 (Merge Sort) —— 分治二叉树思想
# ============================================================

def merge_sort(arr: List[int]) -> List[int]:
    """
    归并排序（自顶向下，递归）
    原理：将数组不断二分（形成一棵二叉划分树），直到长度为 1，然后两两合并有序子序列。
    时间复杂度：O(n log n)  —— 最好、平均、最坏一致
    空间复杂度：O(n)
    稳定排序
    """
    n = len(arr)
    if n <= 1:
        return arr.copy()

    mid = n // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    return _merge(left, right)


def _merge(left: List[int], right: List[int]) -> List[int]:
    """合并两个有序数组"""
    merged: List[int] = []
    i = j = 0
    len_left, len_right = len(left), len(right)

    while i < len_left and j < len_right:
        # 左边优先 -> 稳定排序
        if left[i] <= right[j]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def merge_sort_bottom_up(arr: List[int]) -> List[int]:
    """
    归并排序（自底向上，迭代）
    从长度 1 开始，每次合并相邻的 2^k 长度的子数组。
    避免递归栈开销。
    """
    n = len(arr)
    if n <= 1:
        return arr.copy()

    data = arr.copy()
    width = 1  # 当前合并的子数组长度

    while width < n:
        # 每一轮使用新的 tmp 数组承接结果
        tmp = [0] * n
        for start in range(0, n, 2 * width):
            mid = min(start + width, n)
            end = min(start + 2 * width, n)
            # 合并 data[start:mid] 与 data[mid:end] 到 tmp[start:end]
            i, j, k = start, mid, start
            while i < mid and j < end:
                if data[i] <= data[j]:
                    tmp[k] = data[i]
                    i += 1
                else:
                    tmp[k] = data[j]
                    j += 1
                k += 1
            while i < mid:
                tmp[k] = data[i]
                i += 1
                k += 1
            while j < end:
                tmp[k] = data[j]
                j += 1
                k += 1
        data = tmp
        width *= 2

    return data


# ============================================================
# 工具函数：正确性验证 + 性能对比
# ============================================================

def is_sorted(arr: List[int]) -> bool:
    return all(arr[i] <= arr[i + 1] for i in range(len(arr) - 1))


def benchmark(
    sort_fn: Callable[[List[int]], List[int]],
    data: List[int],
    label: str,
) -> tuple[float, bool]:
    """计时并验证结果，返回 (耗时秒, 是否正确)"""
    start = time.perf_counter()
    result = sort_fn(data)
    elapsed = time.perf_counter() - start
    ok = is_sorted(result) and len(result) == len(data)
    print(f"  {label:<30s}  耗时 {elapsed*1000:8.2f} ms  正确:{ok}")
    return elapsed, ok


# ============================================================
# 演示 / 测试入口
# ============================================================

def _demo_small() -> None:
    """小规模直观演示"""
    sample = [38, 27, 43, 3, 9, 82, 10, 38, 27]
    print("=" * 60)
    print(f"原始数据: {sample}")
    print("-" * 60)

    print(f"[Tree Sort]    -> {tree_sort(sample)}")
    print(f"[Heap Sort]    -> {heap_sort(sample)}")
    print(f"[Heap(Iter)]   -> {heap_sort_iterative(sample)}")
    print(f"[Merge Sort]   -> {merge_sort(sample)}")
    print(f"[Merge(BottomUp)] -> {merge_sort_bottom_up(sample)}")
    print(f"Python 内置     -> {sorted(sample)}")
    print("=" * 60)
    print()


def _demo_benchmark() -> None:
    """中大规模性能对比"""
    random.seed(42)
    n = 20_000
    data_random = [random.randint(-10_000, 10_000) for _ in range(n)]
    data_sorted = list(range(n))                # 已升序（BST 最坏情况）
    data_reversed = list(range(n, 0, -1))        # 已降序

    print(f"数据规模 n = {n}")
    print()

    for name, dataset in [
        ("随机数据",   data_random),
        ("已升序数据", data_sorted),
        ("已降序数据", data_reversed),
    ]:
        print(f"--- {name} ---")
        benchmark(merge_sort,            dataset, "归并排序 (递归)")
        benchmark(merge_sort_bottom_up,  dataset, "归并排序 (自底向上)")
        benchmark(heap_sort,             dataset, "堆排序 (递归)")
        benchmark(heap_sort_iterative,   dataset, "堆排序 (迭代)")
        # 注意：对已升序/降序数据，BST 会退化为链表 -> O(n^2)，
        # 这里用较小的子集单独跑
        if name == "随机数据":
            benchmark(tree_sort, dataset, "BST 树排序")
        else:
            small = dataset[:2000]
            benchmark(tree_sort, small, f"BST 树排序 (n=2000)")
        benchmark(sorted, dataset, "Python 内置 sorted")
        print()


def _demo_edge_cases() -> None:
    """边界情况测试"""
    print("--- 边界情况测试 ---")
    cases: List[tuple[str, List[int]]] = [
        ("空数组",   []),
        ("单元素",   [42]),
        ("两相同",   [5, 5]),
        ("全相同",   [7] * 10),
        ("含负数",   [-1, -3, 2, 0, -2, 1]),
        ("已有序",   list(range(1, 8))),
        ("逆序",     list(range(7, 0, -1))),
    ]
    for label, c in cases:
        r1 = tree_sort(c)
        r2 = heap_sort(c)
        r3 = heap_sort_iterative(c)
        r4 = merge_sort(c)
        r5 = merge_sort_bottom_up(c)
        expected = sorted(c)
        all_ok = (r1 == r2 == r3 == r4 == r5 == expected)
        print(f"  {label:<10s}  结果一致:{all_ok}  out={r1}")
    print()


if __name__ == "__main__":
    _demo_small()
    _demo_edge_cases()
    _demo_benchmark()
