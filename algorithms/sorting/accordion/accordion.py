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


def test_correctness() -> None:
    algorithms = (
        CustomAlgorithm.ACCORDION18,
    )
    count = 0

    for size in range(9):
        for values in itertools.product(range(-2, 3), repeat=size):
            base_list = list(values)
            for reverse in (False, True):
                expected = sorted(base_list, reverse=reverse)
                for algorithm in algorithms:
                    result = Sorter.sort(base_list.copy(),reverse=reverse,algorithm=algorithm)
                    if result != expected:
                        raise AssertionError(f"{algorithm.name}: {base_list},", f"reverse={reverse}, result={result}")
                    count += 1

    print(f"PASS: {count} correctness tests")


def timing_statistics(samples: list[int]) -> str:
    ordered = sorted(samples)
    median = statistics.median(samples) / 1000
    stdev = statistics.pstdev(samples) / 1000
    p95 = ordered[math.ceil(len(ordered) * 0.95) - 1] / 1000

    return (f"Median: {median:.2f}us | " f"StdDev: {stdev:.2f}us | " f"P95: {p95:.2f}us")


def run_all() -> None:
    list_size = int(sys.argv[1]) if len(sys.argv) > 1 else 1_000
    iterations = int(sys.argv[2]) if len(sys.argv) > 2 else 100
    profile_mode = int(sys.argv[3]) if len(sys.argv) > 3 else 0

    if profile_mode == 3:
        test_correctness()
        return

    algorithms = {
        "Accordion18": (Sorter, CustomAlgorithm.ACCORDION18),
    }

    patterns = (
        ["random"] * 30
        + ["duplicates"] * 20
        + ["nearly_sorted"] * 15
        + ["mixed_runs"] * 15
        + ["sorted"] * 5
        + ["reverse_sorted"] * 5
        + ["few_unique"] * 5
        + ["all_equal"] * 5
    )

    extended_patterns = (
        "alternating",
        "sawtooth",
        "organ_pipe",
        "single_outlier",
        "uneven_runs",
        "negative_random",
        "unique_2",
        "unique_5",
        "unique_10",
        "unique_100",
        "unique_1000",
    )

    if len(sys.argv) > 4 and sys.argv[4] == "extended":
        patterns = extended_patterns

    elapsed_ns = {name: 0 for name in algorithms}
    timings = {name: [] for name in algorithms}
    pattern_timings = {
        pattern: {name: [] for name in algorithms}
        for pattern in dict.fromkeys(patterns)
    }
    pattern_elapsed_ns = {
        pattern: {name: 0 for name in algorithms}
        for pattern in dict.fromkeys(patterns)
    }
    pattern_counts = {
        pattern: 0 for pattern in pattern_elapsed_ns
    }
    execution_order = list(algorithms)
    test_patterns = list(
        patterns * ((iterations + len(patterns) - 1) // len(patterns))
    )[:iterations]

    random.shuffle(test_patterns)

    # =====
    # Run benchmarks.

    profiler = cProfile.Profile()
    memory_peaks = {name: [] for name in algorithms}
    pattern_memory_peaks = {
        pattern: {name: [] for name in algorithms}
        for pattern in dict.fromkeys(patterns)
    }
    memory_current = {name: [] for name in algorithms}
    pattern_memory_current = {
        pattern: {name: [] for name in algorithms}
        for pattern in dict.fromkeys(patterns)
    }

    for pattern in test_patterns:
        reverse = random.choice((True, False))
        pattern_counts[pattern] += 1
        base_list = _generate_list(list_size, pattern)
        expected = sorted(base_list, reverse=reverse)
        random.shuffle(execution_order)
        for name in execution_order:
            sorter, algorithm = algorithms[name]
            unsorted_list = base_list.copy()
            if profile_mode == 1:
                profiler.enable()
            elif profile_mode == 2:
                tracemalloc.start()
            start = time.perf_counter_ns()
            sorted_list = sorter.sort(unsorted_list, reverse=reverse, algorithm=algorithm)
            end = time.perf_counter_ns()
            if profile_mode == 1:
                profiler.disable()
            elif profile_mode == 2:
                current, peak = tracemalloc.get_traced_memory()
                tracemalloc.stop()
                memory_peaks[name].append(peak)
                pattern_memory_peaks[pattern][name].append(peak)
                memory_current[name].append(current)
                pattern_memory_current[pattern][name].append(current)
            elapsed_ns[name] += end - start
            pattern_elapsed_ns[pattern][name] += end - start
            timings[name].append(end - start)
            pattern_timings[pattern][name].append(end - start)
            if sorted_list != expected:
                print("FAIL!")
                print(f"Algorithm: {name}")
                print(f"Pattern: {pattern}")
                print(expected, "<- CORRECT")
                print(sorted_list, "<- WRONG")
                print(base_list, "<- ORIGINAL")
                return

    # =====
    # Show benchmark results.

    longest_name_len = max(map(len, algorithms))
    print(f"\nAverage time for {iterations} iterations of {list_size} elements:")
    for name, elapsed in elapsed_ns.items():
        average_us = elapsed / iterations / 1_000
        print(f"{name.ljust(longest_name_len)} :", f"{average_us:.1f}us ({average_us / 1_000:.3f}ms)", timing_statistics(timings[name]))
    for pattern, results in pattern_elapsed_ns.items():
        count = pattern_counts[pattern]
        if count == 0:
            continue
        print(f"\n{pattern.upper()} ({count} iterations):")
        for name, elapsed in results.items():
            average_us = elapsed / count / 1_000
            print(f"{name.ljust(longest_name_len)} :", f"{average_us:.1f}us ({average_us / 1_000:.3f}ms)", timing_statistics(pattern_timings[pattern][name]))
    if profile_mode == 1:
        pstats.Stats(profiler).sort_stats("tottime").print_stats()
    elif profile_mode == 2:
        print("\nMEMORY USAGE (PEAK):")
        for name, peaks in memory_peaks.items():
            print(f"{name.ljust(longest_name_len)} : " f"Avg: {statistics.mean(peaks) / 1024:.2f} KiB | " f"Max: {max(peaks) / 1024:.2f} KiB")
        for pattern, results in pattern_memory_peaks.items():
            if pattern_counts[pattern] == 0:
                continue
            print(f"\n{pattern.upper()}:")
            for name, peaks in results.items():
                print(f"{name.ljust(longest_name_len)} : " f"Avg: {statistics.mean(peaks) / 1024:.2f} KiB | " f"Max: {max(peaks) / 1024:.2f} KiB")
        print("\nMEMORY USAGE (CURRENT):")
        for name, samples in memory_current.items():
            print(f"{name.ljust(longest_name_len)} : " f"Avg: {statistics.mean(samples) / 1024:.2f} KiB | " f"Max: {max(samples) / 1024:.2f} KiB")
        for pattern, results in pattern_memory_current.items():
            if pattern_counts[pattern] == 0:
                continue
            print(f"\n{pattern.upper()}:")
            for name, samples in results.items():
                print(f"{name.ljust(longest_name_len)} : " f"Avg: {statistics.mean(samples) / 1024:.2f} KiB | " f"Max: {max(samples) / 1024:.2f} KiB")


def _generate_list(size: int, pattern: str) -> list[int]:
    match pattern:
        case "random":
            values = list(range(random.randint(0, size) + size))
            random.shuffle(values)
            return values[:size]
        case "duplicates":
            return [random.randrange(max(1, size // 4))
                    for _ in range(size)]
        case "nearly_sorted":
            values = list(range(size))
            for _ in range(size // 20):
                i = random.randrange(size)
                j = random.randrange(size)
                values[i], values[j] = values[j], values[i]
            return values
        case "mixed_runs":
            values = list(range(size))
            block_size = max(1, size // 20)
            blocks = [
                values[i:i + block_size]
                for i in range(0, size, block_size)
            ]
            for block in blocks:
                if random.choice((True, False)):
                    block.reverse()
            random.shuffle(blocks)
            return [value for block in blocks for value in block]
        case "sorted":
            return list(range(size))
        case "reverse_sorted":
            return list(range(size - 1, -1, -1))
        case "few_unique":
            return [random.randrange(5) for _ in range(size)]
        case "all_equal":
            return [42] * size
        case "alternating":
            return [
                i // 2 if i % 2 == 0 else size - 1 - i // 2
                for i in range(size)
            ]
        case "sawtooth":
            period = max(2, size // 20)
            return [i % period for i in range(size)]
        case "organ_pipe":
            return [min(i, size - 1 - i) for i in range(size)]
        case "single_outlier":
            values = list(range(size))
            if size:
                values[size // 2] = -size
            return values
        case "uneven_runs":
            values = list(range(size))
            blocks = []
            start = 0
            while start < size:
                length = random.randint(1, max(1, size // 5))
                block = values[start:start + length]
                if random.choice((True, False)):
                    block.reverse()
                blocks.append(block)
                start += length
            random.shuffle(blocks)
            return [value for block in blocks for value in block]
        case "negative_random":
            return [random.randint(-size, size) for _ in range(size)]
        case pattern if pattern.startswith("unique_"):
            unique_count = min(size, int(pattern.split("_")[1]))
            values = list(range(unique_count))
            values.extend(random.randrange(unique_count) for _ in range(size - unique_count))
            random.shuffle(values)
            return values
        case _:
            raise ValueError(f"Unknown pattern: {pattern}")


if __name__ == "__main__":
    run_all()
    print()
