#
# Accordion Sort
# Copyright (c) 2026 Heikki Kullas
#
# SPDX-License-Identifier: MIT
#

# AI-assisted tool for performance testing and memory profiling.

import ctypes
import itertools
import math
import random
import statistics
import sys
import time
from pathlib import Path

import numpy as np


class MemoryStats(ctypes.Structure):
    _fields_ = [(name, ctypes.c_size_t) for name in (
        "malloc_calls", "realloc_calls", "free_calls",
        "allocated_bytes", "freed_bytes", "current_bytes", "peak_bytes",
    )]


lib = ctypes.CDLL(str(Path("accordion.dll").resolve()))

lib.accordion_sort.argtypes = [
    ctypes.POINTER(ctypes.c_int),
    ctypes.c_size_t,
    ctypes.c_bool
]

lib.accordion_sort.restype = ctypes.c_int

intro_lib = ctypes.CDLL(str(Path("introsort.dll").resolve()))
intro_lib.introsort.argtypes = lib.accordion_sort.argtypes
intro_lib.introsort.restype = lib.accordion_sort.restype


def accordion_sort(values: list[int], reverse: bool = False) -> list[int]:
    length = len(values)
    array = (ctypes.c_int * length)(*values)

    if lib.accordion_sort(array, length, reverse) != 0:
        raise RuntimeError("Accordion Sort failed!")

    return list(array)


def run_memory(list_size: int, patterns: list[str]) -> None:
    random.seed(777)

    profile_lib = ctypes.CDLL("./accordion_mem_prof.dll")

    profile_lib.accordion_sort.argtypes = lib.accordion_sort.argtypes
    profile_lib.accordion_sort.restype = lib.accordion_sort.restype

    try:
        reset = profile_lib.memory_profile_reset
        get_stats = profile_lib.memory_profile_get_stats
    except AttributeError as exc:
        raise RuntimeError("Compile DLL with ACCORDION_MEMORY_PROFILE") from exc

    reset.argtypes = []
    reset.restype = None
    get_stats.argtypes = []
    get_stats.restype = MemoryStats

    if get_stats().current_bytes:
        raise RuntimeError("Outstanding allocations before profiling")
    reset()
    for pattern in patterns:
        values = _generate_list(list_size, pattern)
        reverse = random.choice((True, False))
        expected = sorted(values, reverse=reverse)
        array = (ctypes.c_int * len(values))(*values)
        if profile_lib.accordion_sort(array, len(array), reverse) != 0:
            raise RuntimeError("Accordion Sort failed!")
        if list(array) != expected:
            raise AssertionError(f"Memory benchmark failed: {pattern}")
        if get_stats().current_bytes:
            raise RuntimeError(f"Outstanding allocations after sort: {pattern}")

    stats = get_stats()
    print(f"\nMEMORY PROFILE: {list_size} elements, {len(patterns)} iterations")
    for name in ("malloc_calls", "realloc_calls", "free_calls"):
        print(f"{name:20}: {getattr(stats, name):,}")
    for name in ("allocated_bytes", "freed_bytes", "current_bytes", "peak_bytes"):
        value = getattr(stats, name)
        print(f"{name:20}: {value:,} B ({value / 1024:.2f} KiB)")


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
    median = statistics.median(samples)
    stdev = statistics.pstdev(samples)
    p95 = ordered[math.ceil(len(ordered) * 0.95) - 1]

    return (f"Median: {median:.2f}ns | " f"StdDev: {stdev:.2f}ns | " f"P95: {p95:.2f}ns")


def run_all(list_size: int = 256, iterations: int = 100, profile_mode: int = 0) -> dict[str, int] | None:
    if profile_mode == 1:
        test_correctness()
        return

    if list_size < 0:
        raise ValueError("List size must be non-negative")
    if iterations <= 0:
        raise ValueError("Iterations must be positive")

    algorithms = {
        "Accordion": accordion_sort,
        # "sorted": sorted,
        "Introsort": intro_lib.introsort,
        "NumPy Stable": "stable",
        # "NumPy Heap": "heapsort",
        "NumPy Quick": "quicksort",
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

    if profile_mode == 2:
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

    if profile_mode == 3:
        run_memory(list_size, test_patterns)
        return None

    random.shuffle(test_patterns)
    """
    test_patterns.sort()
    previous_pattern = None
    """

    for pattern in test_patterns:
        """
        if pattern != previous_pattern:
            if previous_pattern is not None:
                print(previous_pattern.upper(), flush=True)
                lib.print_fold_stats()

            previous_pattern = pattern
        """
        reverse = random.choice((True, False))
        pattern_counts[pattern] += 1
        base_list = _generate_list(list_size, pattern)
        expected = sorted(base_list, reverse=reverse)
        random.shuffle(execution_order)
        for name in execution_order:
            unsorted_list = base_list.copy()
            if name in ("Accordion", "Introsort"):
                array = (ctypes.c_int * len(unsorted_list))(*unsorted_list)
                sort_function = (
                    lib.accordion_sort
                    if name == "Accordion"
                    else intro_lib.introsort
                )
                start = time.perf_counter_ns()
                status = sort_function(array, len(array), reverse)
                end = time.perf_counter_ns()
                if status != 0:
                    raise RuntimeError(f"{name} failed!")
                sorted_list = list(array)
            elif name.startswith("NumPy"):
                array = np.array(unsorted_list, dtype=np.int32)
                start = time.perf_counter_ns()
                array.sort(kind=algorithms[name])
                if reverse:
                    array[:] = array[::-1]
                end = time.perf_counter_ns()
                sorted_list = array.tolist()
            else:
                start = time.perf_counter_ns()
                sorted_list = sorted(unsorted_list, reverse=reverse)
                end = time.perf_counter_ns()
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
    """
    if previous_pattern is not None:
        print(previous_pattern.upper(), flush=True)
        lib.print_fold_stats()
    """

    longest_name_len = max(map(len, algorithms))
    print(f"\n==========\nAverage time for {iterations} iterations of {list_size} elements:")
    for name, elapsed in elapsed_ns.items():
        average_us = elapsed / iterations
        print(f"{name.ljust(longest_name_len)} :", f"{average_us:.1f}ns ({average_us / 1_000:.3f}us)", timing_statistics(timings[name]))
    for pattern, results in pattern_elapsed_ns.items():
        count = pattern_counts[pattern]
        if count == 0:
            continue
        print(f"\n{pattern.upper()} ({count} iterations):")
        for name, elapsed in results.items():
            average_us = elapsed / count
            print(f"{name.ljust(longest_name_len)} :", f"{average_us:.1f}ns ({average_us / 1_000:.3f}us)", timing_statistics(pattern_timings[pattern][name]))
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
    test_correctness()

    benchmarks = (
        (100, 100000),
        (1000, 10000),
        (10000, 1000),
        (100000, 500),
        (1000000, 100),
    )

    results = []
    totals = {}
    total_iterations = 0

    for list_size, iterations in benchmarks:
        elapsed = run_all(list_size, iterations)
        if elapsed is None:
            raise RuntimeError("Benchmark did not return results")
        results.append((list_size, iterations, elapsed))
        for name, duration in elapsed.items():
            totals[name] = totals.get(name, 0) + duration
        total_iterations += iterations

    print("\n===== COLLECTIVE BENCHMARK SUMMARY =====")
    header = f"{'Elements':>10} {'Iterations':>12}"
    for name in totals:
        header += f" {name + ' (ns)':>20}"
    print(header)
    for list_size, iterations, elapsed in results:
        row = f"{list_size:>10} {iterations:>12}"
        for name in totals:
            row += f" {elapsed[name] / iterations:>20.2f}"
        print(row)
    print("-" * len(header))
    row = f"{'Overall':>10} {total_iterations:>12}"
    for name, duration in totals.items():
        row += f" {duration / total_iterations:>20.2f}"
    print(row)
    print("\nTotal sorting time:")
    for name, duration in totals.items():
        difference = (duration / totals["Accordion"] - 1) * 100
        print(f"{name:15}: {duration / 1e9:>8.3f}s ({difference:+.2f}%)")
    print("\nOverall averages are weighted by iteration count.")
    print("Differences are relative to Accordion.")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        run_default_suite()
    else:
        if len(sys.argv) not in (3, 4):
            raise SystemExit("Usage: test.py [elements iterations [mode]]")
        profile_mode = int(sys.argv[3]) if len(sys.argv) == 4 else 0
        if profile_mode not in (0, 1, 2, 3):
            raise SystemExit("Mode must be 0, 1, 2 or 3")
        if profile_mode == 1:
            test_correctness()
        else:
            run_all(int(sys.argv[1]), int(sys.argv[2]), profile_mode)
    print()
