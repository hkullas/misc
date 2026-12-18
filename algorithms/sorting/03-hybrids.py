"""
Hybrid sorting algorithms: Intro, Tim and Drift.

In-place: modifies the original list.
Out-of-place: uses additional memory to perform sorting.

Stable: equal values retain their relative order.
Unstable: equal values may change their relative order.
"""

import math
import random
import sys
import time
from enum import Enum


class HybridAlgorithm(Enum):
    INTRO = 1
    TIM = 2
    DRIFT = 3


class Sorter:
    @staticmethod
    def sort(unsorted_list: list[int], reverse: bool, algorithm: HybridAlgorithm) -> list[int]:
        sorted_list = []
        match algorithm:
            case HybridAlgorithm.INTRO:
                sorted_list = Sorter._intro_sort(unsorted_list, reverse)
            case HybridAlgorithm.TIM:
                _ = Sorter._tim_sort()
            case HybridAlgorithm.DRIFT:
                _ = Sorter._drift_sort()
        return sorted_list


    @staticmethod
    def _intro_sort(unsorted_list: list[int], reverse: bool = False) -> list[int]:
        """
        Use for general-purpose sorting when you want quicksort-like speed with a worst-case guarantee.
        Time: O(n log n) | Space: O(log n) | In-place | Unstable
        """

        # NOTE: Start with the quick sort.
        def quick_sort(start_pos: int, end_pos: int, depth: int) -> None:
            if start_pos >= end_pos:
                return
            if end_pos - start_pos < min_size:
                insertion_sort(start_pos, end_pos + 1)
                return
            if depth > max_depth:
                heap_sort(start_pos, end_pos + 1)
                return
            pivot_pos = end_pos
            pivot_num = unsorted_list[pivot_pos]
            separator = start_pos
            for current_pos in range(start_pos, end_pos):
                if (not reverse and unsorted_list[current_pos] > pivot_num) or (reverse and unsorted_list[current_pos] < pivot_num):
                    continue
                if separator == current_pos:
                    separator += 1
                    continue
                unsorted_list[current_pos], unsorted_list[separator] = (unsorted_list[separator], unsorted_list[current_pos])
                separator += 1
            unsorted_list[pivot_pos], unsorted_list[separator] = (unsorted_list[separator], unsorted_list[pivot_pos])
            pivot_pos = separator
            depth += 1
            quick_sort(separator + 1, end_pos, depth)
            quick_sort(start_pos, separator - 1, depth)

        # NOTE: If recursion depth goes "too far", use heap sort instead.
        def heap_sort(start_pos: int, end_pos: int) -> None:
            def heapify(current_parent: int, end_pos: int) -> None:
                left_child = 2 * current_parent + 1 - start_pos
                right_child = left_child + 1
                if left_child >= end_pos:
                    return
                largest_in_node = current_parent
                if (not reverse and unsorted_list[largest_in_node] < unsorted_list[left_child]) or (reverse and unsorted_list[largest_in_node] > unsorted_list[left_child]):
                    largest_in_node = left_child
                if right_child < end_pos and ((not reverse and unsorted_list[largest_in_node] < unsorted_list[right_child]) or (reverse and unsorted_list[largest_in_node] > unsorted_list[right_child])):
                    largest_in_node = right_child
                if largest_in_node != current_parent:
                    unsorted_list[current_parent], unsorted_list[largest_in_node] = (unsorted_list[largest_in_node], unsorted_list[current_parent])
                    heapify(largest_in_node, end_pos)
            def shift_down(current_parent: int, end_pos: int) -> None:
                unsorted_list[start_pos], unsorted_list[end_pos] = (unsorted_list[end_pos], unsorted_list[start_pos])
                while True:
                    left_child = 2 * current_parent + 1 - start_pos
                    right_child = left_child + 1
                    if left_child >= end_pos:
                        break
                    largest_in_node = current_parent
                    if (not reverse and unsorted_list[largest_in_node] < unsorted_list[left_child]) or (reverse and unsorted_list[largest_in_node] > unsorted_list[left_child]):
                        largest_in_node = left_child
                    if right_child < end_pos and ((not reverse and unsorted_list[largest_in_node] < unsorted_list[right_child]) or (reverse and unsorted_list[largest_in_node] > unsorted_list[right_child])):
                        largest_in_node = right_child
                    if largest_in_node == current_parent:
                        break
                    unsorted_list[current_parent], unsorted_list[largest_in_node] = (unsorted_list[largest_in_node], unsorted_list[current_parent])
                    current_parent = largest_in_node
            list_len = end_pos - start_pos
            last_parent = start_pos + (list_len - 2) // 2
            for current_parent in range(last_parent, start_pos - 1, -1):
                heapify(current_parent, end_pos)
            end_pos -= 1
            for i in range(list_len - 1):
                shift_down(start_pos, end_pos - i)

        # NOTE: If size of the list is small enough, use insertion sort instead.
        def insertion_sort(start_pos: int, end_pos: int) -> None:
            for i in range(start_pos + 1, end_pos):
                current_pos = i
                for previous_pos in range(i - 1, start_pos - 1, -1):
                    if (not reverse and unsorted_list[previous_pos] > unsorted_list[current_pos]) or (reverse and unsorted_list[previous_pos] < unsorted_list[current_pos]):
                        unsorted_list[previous_pos], unsorted_list[current_pos] = (unsorted_list[current_pos], unsorted_list[previous_pos])
                        current_pos = previous_pos
                    else:
                        break

        # NOTE: Need to return early for empty lists.
        if len(unsorted_list) == 0:
            return unsorted_list

        # NOTE: Setup for intro sort.
        list_len = len(unsorted_list)
        max_depth = 2 * math.floor(math.log2(list_len))
        min_size = 16
        quick_sort(0, list_len - 1, 0)
        return unsorted_list


    @staticmethod
    def _tim_sort() -> None:
        """
        Use when stable sorting matters or data is already partly ordered.
        Time: O(n log n) | Space: O(n) | Out-of-place | Stable
        """

        # TODO


    @staticmethod
    def _drift_sort() -> None:
        """
        Use for stable sorting that adapts well to partially ordered data and repeated values.
        Time: O(n log n) | Space: O(n) | Out-of-place | Stable
        """

        # TODO


def run_all() -> None:
    # =====
    # Setup proper environment for the tests.

    list_size = 1_000
    if len(sys.argv) > 1 and sys.argv[1].isdigit() and int(sys.argv[1]) < 10_000:
        list_size = int(sys.argv[1])

    iterations = 10
    if len(sys.argv) > 2 and sys.argv[2].isdigit() and int(sys.argv[2]) < 100:
        iterations = int(sys.argv[2])

    algorithms = {
        "Intro": [HybridAlgorithm.INTRO, 0],
        "Tim": [HybridAlgorithm.TIM, 0],
        "Drift": [HybridAlgorithm.DRIFT, 0],
    }

    base_list = list(range(random.randint(0, list_size) + list_size))
    random.shuffle(base_list)

    longest_name_len = 0

    # =====
    # Run tests for all algorithms.

    for k, v in algorithms.items():
        algorithm = v[0]
        elapsed_ms = 0
        for _ in range(iterations):
            unsorted_list = base_list.copy()
            start = time.perf_counter_ns()
            _ = Sorter.sort(unsorted_list, reverse=False, algorithm=algorithm)
            end = time.perf_counter_ns()
            elapsed_ms += (end - start)
        algorithms[k][1] = elapsed_ms // 1_000
        longest_name_len = max(len(k), longest_name_len)

    # =====
    # Show the output to the user.

    for k, v in algorithms.items():
        algorithm = k
        elapsed_ms = v[1]
        if elapsed_ms == 0:
            continue
        average_ms = elapsed_ms // iterations
        print(f"{algorithm.ljust(longest_name_len + 1, " ")}: {average_ms}us")


def run(algorithm: HybridAlgorithm, once: bool = False) -> None:
    # NOTE: Random
    list_one = [3, 7, 2, 5, 6, 1, 9, 4, 0, 8]

    if once:
        _ = Sorter.sort(list_one, False, algorithm)
        return

    # NOTE: Duplicates
    list_two = [3, 7, 2, 2, 6, 1, 9, 9, 0, 8, 10]

    # NOTE: Reverse sorted
    list_three = [9, 8, 7, 6, 5, 4, 3, 2, 1, 0]

    # NOTE: Sorted
    list_four = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]

    # NOTE: Empty
    list_five = []

    # NOTE: Single element
    list_six = [1]

    # NOTE: Two elements
    list_seven = [3, 7]

    # NOTE: All equal
    list_eight = [5, 5, 5, 5, 5, 5, 5, 5, 5, 5]

    # NOTE: Negatives
    list_ninth = [-3, -7, 2, -5, 6, -1, -9, 4, 0, 8, 10]

    # NOTE: Large
    list_tenth = list(range(-50, 50))
    random.shuffle(list_tenth)

    lists = [
        list_one,
        list_two,
        list_three,
        list_four,
        list_five,
        list_six,
        list_seven,
        list_eight,
        list_ninth,
        list_tenth
    ]

    check_value = True

    for unsorted_list in lists:
        # NOTE: Not reversed
        py_sorted_list = sorted(unsorted_list, reverse=False)
        sorted_list = Sorter.sort(unsorted_list, False, algorithm)
        if check_value and sorted_list != py_sorted_list:
            print("NOK! reverse:", False)
            print(py_sorted_list, "<- CORRECT")
            print(sorted_list, "<- WRONG")
            break

        # NOTE: Reversed
        py_sorted_list = sorted(unsorted_list, reverse=True)
        sorted_list = Sorter.sort(unsorted_list, True, algorithm)
        if check_value and sorted_list != py_sorted_list:
            print("NOK! reverse:", True)
            print(py_sorted_list, "<- CORRECT")
            print(sorted_list, "<- WRONG")
            break
    else:
        print("OK!")


if __name__ == "__main__":
    # NOTE: Run all simple algorithms and measure their average time.
    run_all()

    # NOTE: Run any specific algorithm for validation.
    # run(HybridAlgorithm.INTRO, once=False)
