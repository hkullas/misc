#
# Accordion Sort
# Copyright (c) 2026 Heikki Kullas
#
# SPDX-License-Identifier: MIT
#

import cProfile
import heapq
import itertools
import math
import pstats
import random
import statistics
import sys
import time
import tracemalloc
from enum import Enum

from line_profiler import profile


class CustomAlgorithm(Enum):
    ACCORDION18 = 18


class Sorter:
    @staticmethod
    def sort(unsorted_list: list[int], reverse: bool, algorithm: CustomAlgorithm) -> list[int]:
        sorted_list = []
        match algorithm:
            case CustomAlgorithm.ACCORDION18:
                sorted_list = Sorter._accordion18_sort(unsorted_list, reverse)
        return sorted_list


    @staticmethod
    # @profile
    def _accordion18_sort(unsorted_list: list[int], reverse: bool = False) -> list[int]:
        list_len = len(unsorted_list)

        # ==========
        # NOTE: A lite version of Accordion Sort for smaller lists.
        # ==========

        # NOTE: Adjust if needed!
        # ---->
        max_list_len = 256
        max_folds = 6 # NOTE: Must be greater than or equal to 1.
        # <----
        # NOTE: Adjust if needed!

        if list_len <= max_list_len:
            if list_len <= 1:
                return unsorted_list
            first = unsorted_list[0]
            end = 1
            # See if the list values are all identical.
            while end < list_len and unsorted_list[end] == first:
                end += 1
            # If not, see whether the order changes or not.
            if end < list_len:
                if unsorted_list[end] > first:
                    end += 1
                    while end < list_len and unsorted_list[end] >= unsorted_list[end - 1]:
                        end += 1
                else:
                    end += 1
                    while end < list_len and unsorted_list[end] <= unsorted_list[end - 1]:
                        end += 1
            # If already monotonic, return as is, or reverted if needed.
            if end == list_len:
                if (first < unsorted_list[-1] if reverse else first > unsorted_list[-1]):
                    return unsorted_list[::-1]
                return unsorted_list

            # @profile
            def merge_folds(folds: list[list[int]]) -> list[int]:
                # First, see that the order within each fold is correct, and reverse if needed.
                for fold in folds:
                    if (fold[0] < fold[-1] if reverse else fold[0] > fold[-1]):
                        fold.reverse()
                while len(folds) > 1:
                    merged = []
                    # Go through the folds in pairs.
                    for i in range(0, len(folds) - 1, 2):
                        left = folds[i]
                        right = folds[i + 1]
                        # See if they can just be concatenated.
                        if (left[-1] >= right[0] if reverse else left[-1] <= right[0]):
                            merged.append(left + right)
                            continue
                        if (right[-1] >= left[0] if reverse else right[-1] <= left[0]):
                            merged.append(right + left)
                            continue
                        # Otherwise, a balanced pairwise/two-way merge is needed.
                        result = []
                        left_index = 0
                        left_size = len(left)
                        left_value = left[left_index]
                        right_index = 0
                        right_size = len(right)
                        right_value = right[right_index]
                        if reverse:
                            while True:
                                if left_value >= right_value:
                                    result.append(left_value)
                                    left_index += 1
                                    if left_index == left_size:
                                        break
                                    left_value = left[left_index]
                                else:
                                    result.append(right_value)
                                    right_index += 1
                                    if right_index == right_size:
                                        break
                                    right_value = right[right_index]
                        else:
                            while True:
                                if left_value <= right_value:
                                    result.append(left_value)
                                    left_index += 1
                                    if left_index == left_size:
                                        break
                                    left_value = left[left_index]
                                else:
                                    result.append(right_value)
                                    right_index += 1
                                    if right_index == right_size:
                                        break
                                    right_value = right[right_index]
                        # If either side is empty already, get the rest from the opposite.
                        if left_index < left_size:
                            result.extend(left[left_index:])
                        else:
                            result.extend(right[right_index:])
                        merged.append(result)
                    # A single fold is passed to the next round as is.
                    if len(folds) & 1:
                        merged.append(folds[-1])
                    folds = merged
                return folds[0]

            # Setup the accordion; the first fold is the first monotonic set from earlier.
            accordion = [unsorted_list[:end]]
            compressed = []
            for value in unsorted_list[end:]:
                # For each element, see the first fold it fits in (if all values are same, or without breaking that fold's monotonicity).
                for fold in accordion:
                    first = fold[0]
                    last = fold[-1]
                    if first == last or (value >= last if first < last else value <= last):
                        fold.append(value)
                        break
                else:
                    # Otherwise, make sure the accordion is not stretched beyond its limits;
                    # in which case compress the folds by merging them together.
                    if len(accordion) == max_folds:
                        compressed.append(merge_folds(accordion))
                        accordion.clear()
                    # Then, start building another accordion with a new fold.
                    accordion.append([value])
            # If there are folds already merged earlier,
            # merge the latest folds as well,
            # and only then merge everything together.
            if compressed:
                compressed.append(merge_folds(accordion))
                result = merge_folds(compressed)
            else:
                result = merge_folds(accordion)
            return result

        # ==========
        # NOTE: A full version of Accordion Sort for larger lists.
        # ==========

        # @profile
        def detect_order() -> bool:
            direction = 0
            changes = 0
            for i in range(1, sample_size):
                if unsorted_list[i] > unsorted_list[i - 1]:
                    current_direction = 1
                elif unsorted_list[i] < unsorted_list[i - 1]:
                    current_direction = -1
                else:
                    continue
                if direction != 0 and direction != current_direction:
                    changes += 1
                direction = current_direction
            return changes <= sample_size * order_percent // 100

        # @profile
        def bellows_pull_runs() -> None:
            accordion.append([unsorted_list[0]])
            start_pos = 0
            for i in range(start_pos + 1, list_len):
                current_num = unsorted_list[i]
                for fold in accordion:
                    first_num = fold[0]
                    last_num = fold[-1]
                    if first_num == last_num:
                        fold.append(current_num)
                        break
                    if first_num < last_num:
                        if current_num >= last_num:
                            fold.append(current_num)
                            break
                    else:
                        if current_num <= last_num:
                            fold.append(current_num)
                            break
                else:
                    if len(accordion) == accordion_max_size:
                        compressed.append(bellows_push(*accordion))
                        accordion.clear()
                    accordion.append([current_num])

        # @profile
        def bellows_pull() -> None:
            start = 0
            while start < list_len:
                end = start + 1
                first_num = unsorted_list[start]
                while end < list_len and unsorted_list[end] == first_num:
                    end += 1
                if end < list_len:
                    if unsorted_list[end] > first_num:
                        end += 1
                        while end < list_len and unsorted_list[end] >= unsorted_list[end - 1]:
                            end += 1
                    else:
                        end += 1
                        while end < list_len and unsorted_list[end] <= unsorted_list[end - 1]:
                            end += 1
                last_num = unsorted_list[end - 1]
                for fold in accordion:
                    fold_first = fold[0]
                    fold_last = fold[-1]
                    if (fold_first <= fold_last <= first_num <= last_num or fold_first >= fold_last >= first_num >= last_num):
                        fold.extend(unsorted_list[start:end])
                        break
                else:
                    if len(accordion) == accordion_max_size:
                        compressed.append(bellows_push(*accordion))
                        accordion.clear()
                    accordion.append(unsorted_list[start:end])
                start = end

        # @profile
        def bellows_push(*folds: list[int]) -> list[int]:
            current = folds
            current_len = len(current)
            if current_len == 1:
                if (current[0][0] < current[0][-1] if reverse else current[0][0] > current[0][-1]):
                    current[0].reverse()
                return current[0]
            while current_len > 1:
                next_round = []
                for i in range(0, current_len - 1, 2):
                    next_round.append(merge_function(current[i], current[i + 1]))
                if current_len & 1:
                    next_round.append(current[-1])
                current = next_round
                current_len = len(current)
            return current[0]

        # @profile
        def merge(left: list[int], right: list[int]) -> list[int]:
            if not reverse:
                if left[0] > left[-1]:
                    left.reverse()
                if right[0] > right[-1]:
                    right.reverse()
                if left[-1] <= right[0]:
                    return left + right
                if right[-1] <= left[0]:
                    return right + left
            else:
                if left[0] < left[-1]:
                    left.reverse()
                if right[0] < right[-1]:
                    right.reverse()
                if left[-1] >= right[0]:
                    return left + right
                if right[-1] >= left[0]:
                    return right + left
            result = []
            left_index = 0
            right_index = 0
            left_size = len(left)
            right_size = len(right)
            if not reverse:
                while left_index < left_size and right_index < right_size:
                    if left[left_index] <= right[right_index]:
                        result.append(left[left_index])
                        left_index += 1
                    else:
                        result.append(right[right_index])
                        right_index += 1
            else:
                while left_index < left_size and right_index < right_size:
                    if left[left_index] >= right[right_index]:
                        result.append(left[left_index])
                        left_index += 1
                    else:
                        result.append(right[right_index])
                        right_index += 1
            result.extend(left[left_index:])
            result.extend(right[right_index:])
            return result

        # @profile
        def merge_galloping(left: list[int], right: list[int]) -> list[int]:
            if min(len(left), len(right)) < min_len:
                return merge(left, right)
            # @profile
            def gallop(values: list[int], start: int, size: int, target: int, inclusive: bool) -> int:
                # @profile
                def matches(value: int) -> bool:
                    if not reverse:
                        return value <= target if inclusive else value < target
                    return value >= target if inclusive else value > target
                step = 1
                while start + step - 1 < size:
                    if not matches(values[start + step - 1]):
                        break
                    step *= 2
                low = start + step // 2
                high = min(start + step, size)
                while low < high:
                    mid = (low + high) // 2
                    if matches(values[mid]):
                        low = mid + 1
                    else:
                        high = mid
                return low
            if not reverse:
                if left[0] > left[-1]:
                    left.reverse()
                if right[0] > right[-1]:
                    right.reverse()
                if left[-1] <= right[0]:
                    return left + right
                if right[-1] <= left[0]:
                    return right + left
            else:
                if left[0] < left[-1]:
                    left.reverse()
                if right[0] < right[-1]:
                    right.reverse()
                if left[-1] >= right[0]:
                    return left + right
                if right[-1] >= left[0]:
                    return right + left
            result = []
            left_index = 0
            right_index = 0
            left_size = len(left)
            right_size = len(right)
            left_streak = right_streak = 0
            while left_index < left_size and right_index < right_size:
                if (left[left_index] <= right[right_index] if not reverse else left[left_index] >= right[right_index]):
                    result.append(left[left_index])
                    left_index += 1
                    left_streak += 1
                    right_streak = 0
                    if left_streak >= gallop_threshold and left_index < left_size:
                        end = gallop(left, left_index, left_size, right[right_index], True)
                        result.extend(left[left_index:end])
                        left_index = end
                        left_streak = 0
                else:
                    result.append(right[right_index])
                    right_index += 1
                    right_streak += 1
                    left_streak = 0
                    if right_streak >= gallop_threshold and right_index < right_size:
                        end = gallop(right, right_index, right_size, left[left_index], False)
                        result.extend(right[right_index:end])
                        right_index = end
                        right_streak = 0
            result.extend(left[left_index:])
            result.extend(right[right_index:])
            return result

        # @profile
        def k_way_merge(*folds: list[int]) -> list[int]:
            if not folds:
                return []
            for fold in folds:
                if (fold[0] < fold[-1] if reverse else fold[0] > fold[-1]):
                    fold.reverse()
            current: list[list[int]] = list(folds)
            while len(current) > 1:
                next_round = []
                for i in range(0, len(current), max_heap_size):
                    group = current[i:i + max_heap_size]
                    if len(group) == 1:
                        next_round.append(group[0])
                    else:
                        next_round.append(list(heapq.merge(*group, reverse=reverse)))
                current = next_round
            return current[0]

        # NOTE: Adjust if needed!
        # ---->
        sample_size = min(list_len, 128)
        min_len = 16
        gallop_threshold = 5
        accordion_max_size = 6
        order_percent = 40
        max_heap_size = 512
        # <----
        # NOTE: Adjust if needed!

        compressed = []
        accordion = []
        merge_function = merge

        ordered = detect_order()
        if ordered:
            merge_function = merge_galloping
            bellows_pull()
        else:
            bellows_pull_runs()

        sorted_list = []
        if compressed:
            compressed.append(bellows_push(*accordion))
            accordion.clear()
            if ordered:
                sorted_list = bellows_push(*compressed)
            else:
                sorted_list = k_way_merge(*compressed)
        else:
            sorted_list = bellows_push(*accordion)

        return sorted_list
