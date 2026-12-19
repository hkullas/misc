"""
Special sorting algorithms: Patience, Counting, Radix and Bucket.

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


class SpecialAlgorithm(Enum):
    PATIENCE = 1
    COUNTING = 2
    RADIX = 3
    BUCKET = 4


class Sorter:
    @staticmethod
    def sort(unsorted_list: list[int], reverse: bool, algorithm: SpecialAlgorithm) -> list[int]:
        sorted_list = []
        match algorithm:
            case SpecialAlgorithm.PATIENCE:
                sorted_list = Sorter._patience_sort(unsorted_list, reverse)
            case SpecialAlgorithm.COUNTING:
                _ = Sorter._counting_sort()
            case SpecialAlgorithm.RADIX:
                _ = Sorter._radix_sort()
            case SpecialAlgorithm.BUCKET:
                _ = Sorter._bucket_sort()
        return sorted_list


    @staticmethod
    def _patience_sort(unsorted_list: list[int], reverse: bool = False) -> list[int]:
        """
        Use when exploring pile-based sorting or finding a longest increasing subsequence.
        Time: O(n log n) [O(n^2)] | Space: O(n) | Out-of-place | Unstable | Iterative
        """

        # NOTE: Pile each item into corresponding pile.
        def pile(piles: list[list[int]]) -> None:
            for current_pos in range(list_len):
                current_num = unsorted_list[current_pos]
                if len(piles) == 0:
                    piles = [[current_num]]
                    continue
                pile = 0
                # TODO: Instead of linear search, binary search should be more performative.
                for p in range(len(piles)):
                   pile_top_num = piles[p][-1]
                   if (not reverse and pile_top_num >= current_num) or (reverse and pile_top_num <= current_num):
                       pile = p
                       break
                else:
                    piles.append([current_num])
                    continue
                piles[pile].append(current_num)
            drop(piles)

        # NOTE: Drop the top value of the selected pile back into the list.
        def drop(piles: list[list[int]]) -> None:
            non_empty_pile = 0
            for drop in range(list_len):
                from_pile = non_empty_pile
                while len(piles[from_pile]) == 0:
                    from_pile += 1
                non_empty_pile = from_pile
                smallest_num = piles[from_pile][-1]
                # TODO: Instead of linear search, some other (non-binary) search could be used.
                for p in range(len(piles)):
                    pile = piles[p]
                    if len(pile) > 0 and ((not reverse and pile[-1] < smallest_num) or (reverse and pile[-1] > smallest_num)):
                        from_pile = p
                        smallest_num = piles[p][-1]
                unsorted_list[drop] = piles[from_pile].pop()

        # NOTE: Setup for patience sort.
        list_len = len(unsorted_list)
        piles = []
        pile(piles)
        return unsorted_list


    @staticmethod
    def _counting_sort() -> None:
        # TODO:
        pass


    @staticmethod
    def _radix_sort() -> None:
        # TODO:
        pass


    @staticmethod
    def _bucket_sort() -> None:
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
        "Patience": [SpecialAlgorithm.PATIENCE, 0],
        # "Counting": [SpecialAlgorithm.COUNTING, 0],
        # "Radix": [SpecialAlgorithm.RADIX, 0],
        # "Bucket": [SpecialAlgorithm.BUCKET, 0]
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


def run(algorithm: SpecialAlgorithm, once: bool = False) -> None:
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

    # NOTE: Reversed two elements
    list_eight = [6, 4]

    # NOTE: All equal
    list_ninth = [5, 5, 5, 5, 5, 5, 5, 5, 5, 5]

    # NOTE: Negatives
    list_tenth = [2, -9, 1, -2, -5, 3, 6, -1, 5, 0, 10, -7, -6, 8, -3, 9, -8, -4, 4, -10, 7]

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
    # run(SpecialAlgorithm.PATIENCE, once=False)
