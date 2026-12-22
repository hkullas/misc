#
# Accordion Sort
# Copyright (c) 2026 Heikki Kullas
#
# SPDX-License-Identifier: MIT
#

import cProfile
import ctypes
import itertools
import math
import pstats
import random
import statistics
import sys
import time
import tracemalloc
from pathlib import Path

lib = ctypes.CDLL(str(Path("accordion.dll").resolve()))

lib.accordion_sort.argtypes = [
    ctypes.POINTER(ctypes.c_int),
    ctypes.c_size_t,
    ctypes.c_bool
]

lib.accordion_sort.restype = ctypes.c_int


def accordion_sort(values: list[int], reverse: bool = False) -> list[int]:
    length = len(values)
    array = (ctypes.c_int * length)(*values)

    if lib.accordion_sort(array, length, reverse) != 0:
        raise RuntimeError("Accordion Sort failed!")

    return list(array)


#
# The following code is for testing and benchmarking the Accordion Sort implementation.
# AI-assisted code generation was used for these:
#

def test_correctness() -> None:
    count = 0

    def check(values: list[int]) -> None:
        nonlocal count

        for reverse in (False, True):
            expected = sorted(values, reverse=reverse)
            result = accordion_sort(values, reverse=reverse)

            if result != expected:
                raise AssertionError(
                    f"Accordion: size={len(values)}, reverse={reverse}"
                )

            count += 1

    for size in range(9):
        for values in itertools.product(range(-2, 3), repeat=size):
            check(list(values))

    sizes = (10, 100, 255, 256, 257, 258, 1000, 10000, 100000)

    patterns = (
        "random",
        "duplicates",
        "nearly_sorted",
        "mixed_runs",
        "sorted",
        "reverse_sorted",
        "few_unique",
        "all_equal",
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

    for size in sizes:
        for pattern in patterns:
            for _ in range(10):
                check(_generate_list(size, pattern))

    print(f"PASS: {count} correctness tests")


def timing_statistics(samples: list[int]) -> str:
    ordered = sorted(samples)
    median = statistics.median(samples) / 1000
    stdev = statistics.pstdev(samples) / 1000
    p95 = ordered[math.ceil(len(ordered) * 0.95) - 1] / 1000

    return (f"Median: {median:.2f}us | " f"StdDev: {stdev:.2f}us | " f"P95: {p95:.2f}us")


def run_all(list_size: int = 256, iterations: int = 100, profile_mode: int = 0,
            extended: bool = False) -> dict[str, int] | None:

    if profile_mode == 3:
        test_correctness()
        return

    if list_size < 0:
        raise ValueError("List size must be non-negative")
    if iterations <= 0:
        raise ValueError("Iterations must be positive")

    algorithms = {
        "sorted": sorted,
        "Accordion": accordion_sort,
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

    if extended:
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
            unsorted_list = base_list.copy()
            if profile_mode == 1:
                profiler.enable()
            elif profile_mode == 2:
                tracemalloc.start()
            if name == "Accordion":
                array = (ctypes.c_int * len(unsorted_list))(*unsorted_list)
                start = time.perf_counter_ns()
                status = lib.accordion_sort(array, len(array), reverse)
                end = time.perf_counter_ns()
                if status != 0:
                    raise RuntimeError("Accordion Sort failed!")
                sorted_list = list(array)
            else:
                start = time.perf_counter_ns()
                sorted_list = sorted(unsorted_list, reverse=reverse)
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
                raise AssertionError("Benchmark correctness check failed")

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

    return elapsed_ns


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


def run_default_suite() -> None:
    benchmarks = (
        (100, 100000),
        (1000, 10000),
        (10000, 1000),
        (100000, 500),
        (1000000, 100),
    )

    results = []
    total_sorted_ns = 0
    total_accordion_ns = 0
    total_iterations = 0

    for list_size, iterations in benchmarks:
        elapsed = run_all(list_size, iterations)
        if elapsed is None:
            raise RuntimeError("Benchmark did not return results")

        sorted_ns = elapsed["sorted"]
        accordion_ns = elapsed["Accordion"]
        results.append((list_size, iterations, sorted_ns, accordion_ns))
        total_sorted_ns += sorted_ns
        total_accordion_ns += accordion_ns
        total_iterations += iterations

    print("\n===== COLLECTIVE BENCHMARK SUMMARY =====")
    print(f"{'Elements':>10} {'Iterations':>12} {'sorted (us)':>15} {'Accordion (us)':>16} {'Difference':>12}")

    for list_size, iterations, sorted_ns, accordion_ns in results:
        difference = (accordion_ns / sorted_ns - 1) * 100
        print(f"{list_size:>10} {iterations:>12} {sorted_ns / iterations / 1000:>15.2f}", f"{accordion_ns / iterations / 1000:>16.2f} {difference:>+11.2f}%")

    difference = (total_accordion_ns / total_sorted_ns - 1) * 100
    print("-" * 70)
    print(f"{'Overall':>10} {total_iterations:>12} {total_sorted_ns / total_iterations / 1000:>15.2f}", f"{total_accordion_ns / total_iterations / 1000:>16.2f} {difference:>+11.2f}%")
    print(f"Total sorting time: sorted = {total_sorted_ns / 1e9:.3f}s | Accordion = {total_accordion_ns / 1e9:.3f}s")
    print("Overall averages are weighted by iteration count. Negative difference means Accordion is faster.")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        run_default_suite()
    else:
        list_size = int(sys.argv[1])
        iterations = int(sys.argv[2]) if len(sys.argv) > 2 else 100
        profile_mode = int(sys.argv[3]) if len(sys.argv) > 3 else 0
        extended = len(sys.argv) > 4 and sys.argv[4] == "extended"
        run_all(list_size, iterations, profile_mode, extended)
    print()
