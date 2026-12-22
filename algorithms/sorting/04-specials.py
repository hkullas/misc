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
