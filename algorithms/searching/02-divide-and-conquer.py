"""
Divide and Conquer searching algorithms: Binary, Ternary, Jump, Exponential, Fibonacci, Interpolation and Meta Binary
"""

import random
import sys
import time
from enum import Enum


class DnCAlgorithm(Enum):
    BINARY = 1
    TERNARY = 2
    JUMP = 3
    EXPONENTIAL = 4
    FIBONACCI = 5
    INTERPOLATION = 6
    META_BINARY = 7


class Searcher:
    @staticmethod
    def search(num_list: list[int], value: int, algorithm: DnCAlgorithm) -> int:
        result = -1
        match algorithm:
            case DnCAlgorithm.BINARY:
                result = Searcher._binary_search(num_list, value)
            case DnCAlgorithm.TERNARY:
                result = Searcher._ternary_search(num_list, value)
            case DnCAlgorithm.JUMP:
                result = Searcher._jump_search(num_list, value)
            case DnCAlgorithm.EXPONENTIAL:
                result = Searcher._exponential_search(num_list, value)
            case DnCAlgorithm.FIBONACCI:
                result = Searcher._fibonacci_search(num_list, value)
            case DnCAlgorithm.INTERPOLATION:
                result = Searcher._interpolation_search(num_list, value)
            case DnCAlgorithm.META_BINARY:
                result = Searcher._meta_binary_search(num_list, value)
        return result


    @staticmethod
    def _binary_search(num_list: list[int], value: int) -> int:
        if len(num_list) == 0:
            return -1
        start_pos = 0
        end_pos = len(num_list)
        target_pos = -1
        while start_pos < end_pos:
            middle_pos = start_pos + (end_pos - start_pos) // 2
            if num_list[middle_pos] == value:
                target_pos = middle_pos
            if num_list[middle_pos] >= value:
                end_pos = middle_pos
                continue
            if num_list[middle_pos] < value:
                start_pos = middle_pos + 1
                continue
        return target_pos


    @staticmethod
    def _ternary_search(num_list: list[int], value: int) -> int:
        if len(num_list) == 0:
            return -1
        start_pos = 0
        end_pos = len(num_list)
        target_pos = -1
        while start_pos < end_pos:
            middle_left_pos = start_pos + (end_pos - start_pos) // 3
            if num_list[middle_left_pos] == value:
                target_pos = middle_left_pos
            if num_list[middle_left_pos] >= value:
                end_pos = middle_left_pos
                continue
            middle_right_pos = start_pos + 2 * (end_pos - start_pos) // 3
            if num_list[middle_right_pos] == value:
                target_pos = middle_right_pos
            if num_list[middle_right_pos] >= value:
                start_pos = middle_left_pos + 1
                end_pos = middle_right_pos
                continue
            start_pos = middle_right_pos + 1
        return target_pos


    @staticmethod
    def _jump_search(num_list: list[int], value: int) -> int:
        return -1


    @staticmethod
    def _exponential_search(num_list: list[int], value: int) -> int:
        return -1


    @staticmethod
    def _fibonacci_search(num_list: list[int], value: int) -> int:
        return -1


    @staticmethod
    def _interpolation_search(num_list: list[int], value: int) -> int:
        return -1


    @staticmethod
    def _meta_binary_search(num_list: list[int], value: int) -> int:
        return -1


def run() -> None:
    # =====
    # Setup proper environment for the tests.

    base_size = 100_000
    if len(sys.argv) > 1 and sys.argv[1].isdigit() and int(sys.argv[1]) < 1_000_000:
        base_size = int(sys.argv[1])

    iterations = 1_000
    if len(sys.argv) > 2 and sys.argv[2].isdigit() and int(sys.argv[2]) < 10_000:
        iterations = int(sys.argv[2])

    algorithms = {
        "Binary": [DnCAlgorithm.BINARY, 0],
        "Ternary": [DnCAlgorithm.TERNARY, 0],
        # "Jump": [DnCAlgorithm.JUMP, 0],
        # "Exponential": [DnCAlgorithm.EXPONENTIAL, 0],
        # "Fibonacci": [DnCAlgorithm.FIBONACCI, 0],
        # "Interpolation": [DnCAlgorithm.INTERPOLATION, 0],
        # "MetaBinary": [DnCAlgorithm.META_BINARY, 0]
    }

    num_list = list(range(random.randint(0, base_size) + base_size))
    num_list = sorted(random.sample(num_list, k=len(num_list) // 2))

    longest_name_len = 0

    # =====
    # Run tests for all algorithms.

    for k, v in algorithms.items():
        algorithm = v[0]
        elapsed_ns = 0
        oopsie = False
        for _ in range(iterations // 2):
            value = random.choice(num_list)
            target_pos = num_list.index(value)
            start = time.perf_counter_ns()
            result = Searcher.search(num_list, value=value, algorithm=algorithm)
            end = time.perf_counter_ns()
            elapsed_ns += (end - start)
            if target_pos != result:
                print("NOK!")
                print(value, "!=", result)
                oopsie = True
                break
        if oopsie:
            break
        for _ in range(iterations // 2):
            value = -999
            target_pos = -1
            start = time.perf_counter_ns()
            result = Searcher.search(num_list, value=value, algorithm=algorithm)
            end = time.perf_counter_ns()
            elapsed_ns += (end - start)
            if target_pos != result:
                print("NOK!")
                print(value, "!=", result)
                oopsie = True
                break
        if oopsie:
            break
        algorithms[k][1] = elapsed_ns
        longest_name_len = max(len(k), longest_name_len)

    # =====
    # Show the output to the user.

    print(f"\nAverage time for ~{iterations} iterations of {len(num_list)} elements:")

    for k, v in algorithms.items():
        algorithm = k
        elapsed_ns = v[1]
        average_ns = elapsed_ns // iterations
        print(f"{algorithm.ljust(longest_name_len + 1, " ")}: {average_ns}ns ({average_ns / 1_000:.5f}us)")


if __name__ == "__main__":
    run()
