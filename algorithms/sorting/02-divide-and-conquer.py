"""
Divide and Conquer sorting algorithms: Merge, Quick, Heap and Shell.

In-place: modifies the original list.
Out-of-place: uses additional memory to perform sorting.

Stable: equal values retain their relative order.
Unstable: equal values may change their relative order.

Definitions separated by a forward slash are <AVERAGE / WORST>,
whereas definition declared in square brackets means specifically this implementation of it.
"""

import random
import sys
import time
from enum import Enum


class DnCAlgorithm(Enum):
    MERGE = 1
    QUICK = 2
    HEAP = 3
    SHELL = 4


class Sorter:
    @staticmethod
    def sort(unsorted_list: list[int], reverse: bool, algorithm: DnCAlgorithm) -> list[int]:
        sorted_list = []
        match algorithm:
            case DnCAlgorithm.MERGE:
                sorted_list = Sorter._merge_sort(unsorted_list, reverse)
            case DnCAlgorithm.QUICK:
                sorted_list = Sorter._quick_sort(unsorted_list, reverse)
            case DnCAlgorithm.HEAP:
                sorted_list = Sorter._heap_sort(unsorted_list, reverse)
            case DnCAlgorithm.SHELL:
                _ = Sorter._shell_sort()
        return sorted_list


    @staticmethod
    def _merge_sort(unsorted_list: list[int], reverse: bool = False) -> list[int]:
        """
        Linked lists, external sorting, stability needed.
        Time: O(n log n) | Space: O(n) | Out-of-place | Stable | Recursive
        """

        # NOTE: Keep splitting the list in half until only one item remains in that list.
        def split(split_list: list[int]) -> list[int]:
            split_list_len = len(split_list)
            if split_list_len <= 1:
                return split_list
            left_half = split_list[:split_list_len // 2]
            if len(left_half) > 1:
                left_half = split(left_half)
            right_half = split_list[split_list_len // 2:]
            if len(right_half) > 1:
                right_half = split(right_half)
            return merge(left_half, right_half)

        # NOTE: Merge the two halves together by comparing the first/next index of each halves.
        def merge(left_half: list[int], right_half: list[int]) -> list[int]:
            sorted_list = []
            left_pos = 0
            right_pos = 0
            while len(sorted_list) < len(left_half) + len(right_half):
                if left_pos >= len(left_half):
                    sorted_list.append(right_half[right_pos])
                    right_pos += 1
                    continue
                if right_pos >= len(right_half):
                    sorted_list.append(left_half[left_pos])
                    left_pos += 1
                    continue
                if (not reverse and left_half[left_pos] > right_half[right_pos]) or (reverse and left_half[left_pos] < right_half[right_pos]):
                    sorted_list.append(right_half[right_pos])
                    right_pos += 1
                else:
                    sorted_list.append(left_half[left_pos])
                    left_pos += 1
            return sorted_list

        return split(unsorted_list)


    @staticmethod
    def _quick_sort(unsorted_list: list[int], reverse: bool = False) -> list[int]:
        """
        General in-memory sorting, usually fastest in practice.
        Time: O(n log n) / O(n^2) | Space: O(log n) / O(n) | In-place | Unstable | Recursive
        """

        # NOTE: Find a pivot point, move it to the last index, move every smaller number to the left hand side and split the list, and then repeat.
        def partition(start_pos: int, end_pos: int) -> None:
            if start_pos >= end_pos:
                return
            pivot_pos = end_pos # TODO: Could use median-of-three between the first, middle and last value instead.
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
            partition(start_pos, separator - 1)
            partition(separator + 1, end_pos)

        partition(0, len(unsorted_list) - 1)
        return unsorted_list


    @staticmethod
    def _heap_sort(unsorted_list: list[int], reverse: bool = False) -> list[int]:
        """
        Guaranteed n log n with low memory.
        Time: O(n log n) | Space: O(1) [O(log n)] | In-place | Unstable | Recursive
        """

        # NOTE: Build a max heap (binary tree) in reverse order, so that every parent is bigger than its children.
        def heapify(current_parent: int, end_pos: int) -> None:
            left_child = 2 * current_parent + 1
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

        # NOTE: Tuple swap, shrink the list and sink the root parent, and then repeat.
        def shift_down(current_parent: int, end_pos: int) -> None:
            unsorted_list[0], unsorted_list[end_pos] = (unsorted_list[end_pos], unsorted_list[0])
            while True:
                left_child = 2 * current_parent + 1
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

        # NOTE: Setup for heap sort.
        list_len = len(unsorted_list)
        last_parent = (list_len - 2) // 2
        for current_parent in range(last_parent, -1, -1):
            heapify(current_parent, list_len)
        end_pos = list_len - 1
        for i in range(end_pos):
            shift_down(0, end_pos - i)
        return unsorted_list


    @staticmethod
    def _shell_sort() -> None:
        # TODO
        pass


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
        "Merge": [DnCAlgorithm.MERGE, 0],
        "Quick": [DnCAlgorithm.QUICK, 0],
        "Heap": [DnCAlgorithm.HEAP, 0],
        # "Shell": [DnCAlgorithm.SHELL, 0]
    }

    full_random = True

    if full_random:
        # NOTE: Completely randomized list.
        base_list = list(range(random.randint(0, list_size) + list_size))
        random.shuffle(base_list)
    else:
        # NOTE: More of a "real life" randomization.
        base_list = list(range(200, 400)) + list(range(800, 600, -1)) + list(range(200)) + list(range(599, 399, -1)) + list(range(800, 1000))

    longest_name_len = 0

    # =====
    # Run tests for all algorithms.

    for k, v in algorithms.items():
        algorithm = v[0]
        elapsed_ns = 0
        oopsie = False
        for _ in range(iterations):
            unsorted_list = base_list.copy()
            py_sorted_list = sorted(unsorted_list, reverse=False)
            start = time.perf_counter_ns()
            sorted_list = Sorter.sort(unsorted_list, reverse=False, algorithm=algorithm)
            if sorted_list != py_sorted_list:
                print("NOK! reverse:", False)
                print(py_sorted_list, "<- CORRECT")
                print(sorted_list, "<- WRONG")
                oopsie = True
                break
            end = time.perf_counter_ns()
            elapsed_ns += (end - start)
        if oopsie:
            break
        algorithms[k][1] = elapsed_ns // 1_000
        longest_name_len = max(len(k), longest_name_len)

    # =====
    # Show the output to the user.

    print(f"\nAverage time for {iterations} iterations of {list_size} elements:")

    for k, v in algorithms.items():
        algorithm = k
        elapsed_us = v[1]
        average_us = elapsed_us // iterations
        print(f"{algorithm.ljust(longest_name_len + 1, " ")}: {average_us}us")


def run(algorithm: DnCAlgorithm, once: bool = False) -> None:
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
        copy_list = unsorted_list.copy()

        # NOTE: Not reversed
        py_sorted_list = sorted(unsorted_list, reverse=False)
        sorted_list = Sorter.sort(unsorted_list, False, algorithm)
        if check_value and sorted_list != py_sorted_list:
            print("NOK!")
            print(py_sorted_list, "<- CORRECT")
            print(sorted_list, "<- WRONG")
            break

        # NOTE: Reversed
        py_sorted_list = sorted(copy_list, reverse=True)
        sorted_list = Sorter.sort(copy_list, True, algorithm)
        if check_value and sorted_list != py_sorted_list:
            print("NOK!")
            print(py_sorted_list, "<- CORRECT")
            print(sorted_list, "<- WRONG")
            break
    else:
        print("OK!")


if __name__ == "__main__":
    # NOTE: Run all simple algorithms and measure their average time.
    run_all()

    # NOTE: Run any specific algorithm for validation.
    # run(DnCAlgorithm.HEAP, once=False)
