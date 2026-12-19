"""
Hybrid sorting algorithms: Intro, Tim and Drift.

In-place: modifies the original list.
Out-of-place: uses additional memory to perform sorting.

Stable: equal values retain their relative order.
Unstable: equal values may change their relative order.

Definitions separated by a forward slash are <AVERAGE / WORST>,
whereas definition declared in square brackets means specifically this implementation of it.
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
                sorted_list = Sorter._tim_sort(unsorted_list, reverse)
            case HybridAlgorithm.DRIFT:
                _ = Sorter._drift_sort()
        return sorted_list


    @staticmethod
    def _intro_sort(unsorted_list: list[int], reverse: bool = False) -> list[int]:
        """
        Use for general-purpose sorting when you want quicksort-like speed with a worst-case guarantee.
        Time: O(n log n) | Space: O(log n) | In-place | Unstable | Recursive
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
            depth += 1
            quick_sort(separator + 1, end_pos, depth)
            quick_sort(start_pos, separator - 1, depth)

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
    def _tim_sort(unsorted_list: list[int], reverse: bool = False) -> list[int]:
        """
        Use when stable sorting matters or data is already partly ordered.
        Time: O(n log n) | Space: O(n) | Out-of-place | Stable
        """

        # NOTE: Get the min run size by halving the list size until it is less than the threshold, and add 1 if any division discards a remainder.
        def get_min_run_size(threshold: int) -> int:
            base = threshold
            if list_len < base:
                return list_len
            min_run = list_len
            remainder = 0
            while min_run >= base:
                if remainder == 0 and min_run & 1 == 1:
                    remainder = 1
                min_run //= 2
            return min_run + remainder

        # NOTE: Identify ascending and descending runs.
        def identify_runs() -> None:
            start_pos = 0
            current_pos = start_pos
            next_pos = current_pos + 1
            end_pos = start_pos
            is_ascending = (not reverse and unsorted_list[current_pos] <= unsorted_list[next_pos]) or (reverse and unsorted_list[current_pos] >= unsorted_list[next_pos])
            was_ascending = is_ascending
            while next_pos < list_len:
                current_pos += 1
                next_pos += 1
                if next_pos >= list_len:
                    break
                is_ascending = (not reverse and unsorted_list[current_pos] <= unsorted_list[next_pos]) or (reverse and unsorted_list[current_pos] >= unsorted_list[next_pos])
                if is_ascending == was_ascending:
                    continue
                check_if_reverse(start_pos, current_pos, was_ascending)
                end_pos = check_if_extend_and_stack(start_pos, current_pos, next_pos)
                check_if_merge()
                start_pos = end_pos
                current_pos = start_pos
                next_pos = current_pos + 1
                end_pos = next_pos
                if next_pos >= list_len:
                    break
                is_ascending = (not reverse and unsorted_list[current_pos] <= unsorted_list[next_pos]) or (reverse and unsorted_list[current_pos] >= unsorted_list[next_pos])
                was_ascending = is_ascending
            last_len = len(unsorted_list[start_pos:])
            if last_len == 1:
                stack.append([start_pos, last_len])
                check_if_merge()
            if last_len > 1:
                check_if_reverse(start_pos, current_pos, was_ascending)
                end_pos = check_if_extend_and_stack(start_pos, current_pos, next_pos)
                check_if_merge()

        # NOTE: If the latest run was descending, reverse the order in-place.
        def check_if_reverse(start_pos: int, current_pos: int, was_ascending: bool) -> None:
            if not was_ascending:
                first_pos = start_pos
                last_pos = current_pos
                while first_pos < last_pos:
                    unsorted_list[first_pos], unsorted_list[last_pos] = (unsorted_list[last_pos], unsorted_list[first_pos])
                    first_pos += 1
                    last_pos -= 1

        # NOTE: Extend the run if its size was smaller than minimum run size before pushing the run to the stack.
        def check_if_extend_and_stack(start_pos: int, current_pos: int, next_pos: int) -> int:
            end_pos = next_pos
            if current_pos - start_pos + 1 < min_run:
                end_pos = min(start_pos + min_run, list_len)
                insertion_sort(start_pos, end_pos)
            stack.append([start_pos, end_pos - start_pos])
            return end_pos

        # NOTE: Insertion sort the run if it was extended.
        def insertion_sort(start_pos: int, end_pos: int) -> None:
            for i in range(start_pos + 1, end_pos):
                current_pos = i
                for previous_pos in range(i - 1, start_pos - 1, -1):
                    if (not reverse and unsorted_list[previous_pos] > unsorted_list[current_pos]) or (reverse and unsorted_list[previous_pos] < unsorted_list[current_pos]):
                        unsorted_list[previous_pos], unsorted_list[current_pos] = (unsorted_list[current_pos], unsorted_list[previous_pos])
                        current_pos = previous_pos
                    else:
                        break

        # NOTE: Check if earlier runs in stack need to be merged after pushing the latest run to the stack.
        def check_if_merge(last: bool = False) -> None:
            # TODO: Instead of "bi-comparison" it should be "tri-comparison";
            # such as A>B+C (where B is the "baseline") and, if needed to, B>C.
            for current_stack in range(len(stack) - 1, -1, -1):
                if len(stack) <= 1:
                    break
                if last or stack[current_stack][1] >= stack[current_stack - 1][1]:
                    from_pos = stack[current_stack - 1][0]
                    to_pos = stack[current_stack][0] + stack[current_stack][1]
                    unsorted_list[from_pos:to_pos] = merge_sort(unsorted_list[from_pos:from_pos + stack[current_stack - 1][1]], unsorted_list[stack[current_stack][0]:to_pos])
                    stack.pop()
                    stack[-1] = [from_pos, to_pos - from_pos]
                else:
                    break

        # NOTE: Merge the two runs together.
        def merge_sort(left_half: list[int], right_half: list[int]) -> list[int]:
            sorted_slice = []
            left_pos = 0
            right_pos = 0
            while len(sorted_slice) < len(left_half) + len(right_half):
                if left_pos >= len(left_half):
                    sorted_slice.append(right_half[right_pos])
                    right_pos += 1
                    continue
                if right_pos >= len(right_half):
                    sorted_slice.append(left_half[left_pos])
                    left_pos += 1
                    continue
                if (not reverse and left_half[left_pos] > right_half[right_pos]) or (reverse and left_half[left_pos] < right_half[right_pos]):
                    sorted_slice.append(right_half[right_pos])
                    right_pos += 1
                else:
                    sorted_slice.append(left_half[left_pos])
                    left_pos += 1
            return sorted_slice

        # NOTE: Need to return early for empty lists and lists with length of 1.
        if len(unsorted_list) <= 1:
            return unsorted_list

        # NOTE: Setup for the tim sort.
        list_len = len(unsorted_list)
        min_run = get_min_run_size(64)
        stack = []
        identify_runs()
        check_if_merge(last=True)
        return unsorted_list


    @staticmethod
    def _drift_sort() -> None:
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
        "Intro": [HybridAlgorithm.INTRO, 0],
        "Tim": [HybridAlgorithm.TIM, 0],
        # "Drift": [HybridAlgorithm.DRIFT, 0],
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
            end = time.perf_counter_ns()
            elapsed_ns += (end - start)
            if sorted_list != py_sorted_list:
                print("NOK! reverse:", False)
                print(py_sorted_list, "<- CORRECT")
                print(sorted_list, "<- WRONG")
                oopsie = True
                break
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


def run(algorithm: HybridAlgorithm, once: bool = False) -> None:
    # NOTE: Random
    list_one = [16, 14, 8, 9, 15, 1, 3, 6, 7, 17, 5, 4, 0, 2, 18, 20, 19, 11, 10, 12, 13]

    if once:
        _ = Sorter.sort(list_one, False, algorithm)
        return

    # NOTE: Duplicates
    list_two = [9, 2, 13, 4, 4, 11, 3, 10, 10, 2, 6, 1, 0, 8, 7, 5, 6, 8, 14, 12, 15]

    # NOTE: Reverse sorted
    list_three = [20, 19, 18, 17, 16, 15, 14, 13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0]

    # NOTE: Sorted
    list_four = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20]

    # NOTE: Empty
    list_five = []

    # NOTE: Single element
    list_six = [1]

    # NOTE: Two elements
    list_seven = [3, 7]

    # NOTE: All equal
    list_eight = [5, 5, 5, 5, 5, 5, 5, 5, 5, 5]

    # NOTE: Negatives
    list_ninth = [2, -9, 1, -2, -5, 3, 6, -1, 5, 0, 10, -7, -6, 8, -3, 9, -8, -4, 4, -10, 7]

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
            print("NOK! reverse:", False)
            print(py_sorted_list, "<- CORRECT")
            print(sorted_list, "<- WRONG")
            break

        # NOTE: Reversed
        py_sorted_list = sorted(copy_list, reverse=True)
        sorted_list = Sorter.sort(copy_list, True, algorithm)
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
    # run(HybridAlgorithm.TIM, once=False)
