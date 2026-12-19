"""
Simple sorting algorithms: Bubble, Selection, Insertion, Cocktail Shaker and Comb.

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


class SimpleAlgorithm(Enum):
    BUBBLE = 1
    SELECTION = 2
    INSERTION = 3
    COCKTAIL_SHAKER = 4
    COMB = 5


class Sorter:
    @staticmethod
    def sort(unsorted_list: list[int], reverse: bool, algorithm: SimpleAlgorithm) -> list[int]:
        sorted_list = []
        match algorithm:
            case SimpleAlgorithm.BUBBLE:
                sorted_list = Sorter._bubble_sort(unsorted_list, reverse)
            case SimpleAlgorithm.SELECTION:
                sorted_list = Sorter._selection_sort(unsorted_list, reverse)
            case SimpleAlgorithm.INSERTION:
                sorted_list = Sorter._insertion_sort(unsorted_list, reverse)
            case SimpleAlgorithm.COCKTAIL_SHAKER:
                _ = Sorter._cocktail_shaker_sort()
            case SimpleAlgorithm.COMB:
                _ = Sorter._comb_sort()
        return sorted_list


    @staticmethod
    def _bubble_sort(unsorted_list: list[int], reverse: bool = False) -> list[int]:
        """
        For educational purposes only.
        Time: O(n^2) | Space: O(1) | In-place | Stable | Iterative
        """

        list_len = len(unsorted_list)
        for start_pos in range(list_len - 1):
            swapped = False
            for curr_pos in range(list_len - 1 - start_pos):
                next_pos = curr_pos + 1
                if (not reverse and unsorted_list[curr_pos] > unsorted_list[next_pos]) or (reverse and unsorted_list[curr_pos] < unsorted_list[next_pos]):
                    unsorted_list[curr_pos], unsorted_list[next_pos] = (unsorted_list[next_pos], unsorted_list[curr_pos])
                    swapped = True
            if not swapped:
                break
        return unsorted_list


    @staticmethod
    def _selection_sort(unsorted_list: list[int], reverse: bool = False) -> list[int]:
        """
        Used when swaps are costly, like on flash memory.
        Time: O(n^2) | Space: O(1) | In-place | Unstable | Iterative
        """

        list_len = len(unsorted_list)
        for current_pos in range(list_len - 1):
            smallest_pos = current_pos
            smallest_num = unsorted_list[current_pos]
            for j in range(current_pos + 1, list_len):
                if (not reverse and unsorted_list[j] < smallest_num) or (reverse and unsorted_list[j] > smallest_num):
                    smallest_pos = j
                    smallest_num = unsorted_list[j]
            if current_pos != smallest_pos:
                unsorted_list[current_pos], unsorted_list[smallest_pos] = (unsorted_list[smallest_pos], unsorted_list[current_pos])
        return unsorted_list


    @staticmethod
    def _insertion_sort(unsorted_list: list[int], reverse: bool = False) -> list[int]:
        """
        Used for small or nearly sorted lists.
        Time: O(n^2) | Space: O(1) | In-place | Stable | Iterative
        """

        list_len = len(unsorted_list)
        for i in range(1, list_len):
            current_pos = i
            for previous_pos in range(i - 1, -1, -1):
                if (not reverse and unsorted_list[previous_pos] > unsorted_list[current_pos]) or (reverse and unsorted_list[previous_pos] < unsorted_list[current_pos]):
                    unsorted_list[previous_pos], unsorted_list[current_pos] = (unsorted_list[current_pos], unsorted_list[previous_pos])
                    current_pos = previous_pos
                else:
                    break
        return unsorted_list


    @staticmethod
    def _cocktail_shaker_sort() -> None:
        # TODO
        pass


    @staticmethod
    def _comb_sort() -> None:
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
        "Bubble": [SimpleAlgorithm.BUBBLE, 0],
        "Selection": [SimpleAlgorithm.SELECTION, 0],
        "Insertion": [SimpleAlgorithm.INSERTION, 0],
        # "CocktailShaker": [SimpleAlgorithm.COCKTAIL_SHAKER, 0],
        # "Comb": [SimpleAlgorithm.COMB, 0]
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
        elapsed_ms = 0
        oopsie = False
        for _ in range(iterations):
            unsorted_list = base_list.copy()
            py_sorted_list = sorted(unsorted_list, reverse=False)
            start = time.perf_counter()
            sorted_list = Sorter.sort(unsorted_list, reverse=False, algorithm=algorithm)
            end = time.perf_counter()
            elapsed_ms += (end - start)
            if sorted_list != py_sorted_list:
                print("NOK! reverse:", False)
                print(py_sorted_list, "<- CORRECT")
                print(sorted_list, "<- WRONG")
                oopsie = True
                break
        if oopsie:
            break
        algorithms[k][1] = elapsed_ms * 1_000_000
        longest_name_len = max(len(k), longest_name_len)

    # =====
    # Show the output to the user.

    print(f"\nAverage time for {iterations} iterations of {list_size} elements:")

    for k, v in algorithms.items():
        algorithm = k
        elapsed_us = v[1]
        average_us = elapsed_us // iterations
        print(f"{algorithm.ljust(longest_name_len + 1, " ")}: {average_us}us ({average_us // 1_000}ms)")


def run(algorithm: SimpleAlgorithm) -> None:
    # NOTE: Random
    list_one = [3, 7, 2, 5, 6, 1, 9, 4, 0, 8]

    # NOTE: Duplicates
    list_two = [3, 7, 2, 2, 6, 1, 9, 9, 0, 8]

    # NOTE: Reverse sorted
    list_three = [9, 8, 7, 6, 5, 4, 3, 2, 1, 0]

    # NOTE: Sorted
    list_four = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]

    # NOTE: Empty
    list_five = []

    # NOTE: Single element
    list_six = [1]

    # NOTE: Two elements
    list_seven = [3, 7]

    # NOTE: All equal
    list_eight = [5, 5, 5, 5, 5, 5, 5, 5, 5, 5]

    # NOTE: Negatives
    list_ninth = [-3, -7, 2, -5, 6, -1, -9, 4, 0, 8]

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

    for unsorted_list in lists:
        copy_list = unsorted_list.copy()

        # NOTE: Not reversed
        py_sorted_list = sorted(unsorted_list, reverse=False)
        sorted_list = Sorter.sort(unsorted_list, False, algorithm)
        if sorted_list != py_sorted_list:
            print("NOK!")
            print(py_sorted_list, "<- CORRECT")
            print(sorted_list, "<- WRONG")
            break

        # NOTE: Reversed
        py_sorted_list = sorted(copy_list, reverse=True)
        sorted_list = Sorter.sort(copy_list, True, algorithm)
        if sorted_list != py_sorted_list:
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
    # run(SimpleAlgorithm.INSERTION)
