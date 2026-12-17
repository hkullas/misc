"""
Simple algorithms: Extract, Bubble, Selection, Insertion, Cocktail Shaker and Comb.

In-place: modifies the original list.
Out-of-place: uses additional memory to perform sorting.

Stable: equal values retain their relative order.
Unstable: equal values may change their relative order.
"""

import random
import sys
import time
from enum import Enum


class SimpleAlgorithm(Enum):
    EXTRACT = 0
    BUBBLE = 1
    SELECTION = 2
    INSERTION = 3
    COCKTAIL_SHAKER = 4
    COMB = 5


class Sorter:
    @staticmethod
    def sort(unsorted_list: list[int], reverse: bool = False, algorithm: SimpleAlgorithm = SimpleAlgorithm.EXTRACT) -> list[int]:

        # =====
        # Override if need to during development.

        # TODO

        # =====
        # Run the test and return the sorted list.

        sorted_list = []
        match algorithm:
            case SimpleAlgorithm.EXTRACT:
                pass # _ = Sorter._extract_sort()
            case SimpleAlgorithm.BUBBLE:
                sorted_list = Sorter._bubble_sort(unsorted_list, reverse)
            case SimpleAlgorithm.SELECTION:
                pass # _ = Sorter._selection_sort()
            case SimpleAlgorithm.INSERTION:
                pass # _ = Sorter._insertion_sort()
            case SimpleAlgorithm.COCKTAIL_SHAKER:
                pass # _ = Sorter._cocktail_shaker_sort()
            case SimpleAlgorithm.COMB:
                pass # _ = Sorter._comb_sort()
        return sorted_list


    @staticmethod
    def _extract_sort(unsorted_list: list[int], reverse: bool = False) -> None:
        """
        For educational purposes only.
        Time: O(n^2) | Space: O(n) | Out-of-place | Stable
        """


    @staticmethod
    def _bubble_sort(unsorted_list: list[int], reverse: bool = False) -> list[int]:
        """
        For educational purposes only.
        Time: O(n^2) | Space: O(1) | In-place | Stable
        """
        list_len = len(unsorted_list)
        for i in range(list_len - 1):
            swapped = False
            for curr_ind in range(list_len - 1 - i):
                next_ind = curr_ind + 1
                if unsorted_list[curr_ind] > unsorted_list[next_ind]:
                    unsorted_list[curr_ind], unsorted_list[next_ind] = (unsorted_list[next_ind], unsorted_list[curr_ind])
                    swapped = True
            if not swapped:
                break
        return unsorted_list


    @staticmethod
    def _selection_sort(unsorted_list: list[int], reverse: bool = False) -> None:
        """
        Used when swaps are costly, like on flash memory.
        Time: O(n^2) | Space: O(1) | In-place | Unstable
        """


    @staticmethod
    def _insertion_sort(unsorted_list: list[int], reverse: bool = False) -> None:
        """
        Used for small or nearly sorted lists.
        Time: O(n^2) | Space: O(1) | In-place | Stable
        """


    @staticmethod
    def _cocktail_shaker_sort(unsorted_list: list[int], reverse: bool = False) -> None:
        """
        Used rarely, mostly for teaching or nearly sorted data.
        Time: O(n^2) | Space: O(1) | In-place | Stable
        """


    @staticmethod
    def _comb_sort(unsorted_list: list[int], reverse: bool = False) -> None:
        """
        Used occasionally where a simple, low-memory sort is needed.
        Time: O(n log n) | Space: O(1) | In-place | Unstable
        """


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
        "Extract": [SimpleAlgorithm.EXTRACT, 0],
        "Bubble": [SimpleAlgorithm.BUBBLE, 0],
        "Selection": [SimpleAlgorithm.SELECTION, 0],
        "Insertion": [SimpleAlgorithm.INSERTION, 0],
        "CocktailShaker": [SimpleAlgorithm.COCKTAIL_SHAKER, 0],
        "Comb": [SimpleAlgorithm.COMB, 0]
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
            start = time.perf_counter()
            _ = Sorter.sort(unsorted_list, algorithm=algorithm)
            end = time.perf_counter()
            elapsed_ms += (end - start) * 1_000
        algorithms[k][1] = elapsed_ms
        longest_name_len = max(len(k), longest_name_len)

    # =====
    # Show the output to the user.

    for k, v in algorithms.items():
        algorithm = k
        elapsed_ms = v[1]
        if elapsed_ms == 0:
            continue
        average_ms = elapsed_ms // iterations
        print(f"{algorithm.ljust(longest_name_len + 1, " ")}: {average_ms}ms")


def run(algorithm: SimpleAlgorithm, reverse: bool) -> None:
    # NOTE: Random
    list_one = [3, 7, 2, 5, 6, 1, 9, 4, 0, 8]

    # NOTE: Duplicates
    list_two = [3, 7, 2, 2, 6, 1, 9, 9, 0, 8]

    # NOTE: Reverse sorted
    list_three = [9, 8, 7, 6, 5, 4, 3, 2, 1, 0]

    # NOTE: Sorted
    list_four = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]

    lists = [
        list_one,
        list_two,
        list_three,
        list_four
    ]

    for unsorted_list in lists:
        py_sorted_list = sorted(unsorted_list.copy())
        sorted_list = Sorter.sort(unsorted_list, reverse, algorithm)
        if sorted_list != py_sorted_list:
            print(f"An unexpected error occurred with {algorithm}")
            break
    else:
        print("OK!")


if __name__ == "__main__":

    # =====
    # Run all simple algorithms and measure their average time.

    run_all()

    # =====
    # Run any specific algorithm for validation.

    # run(SimpleAlgorithm.BUBBLE, False)
