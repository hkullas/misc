"""
Simple searching algorithms: Linear and Sentinel Linear
"""

import random
import sys
import time
from enum import Enum


class SimpleAlgorithm(Enum):
    LINEAR = 1
    SENTINEL_LINEAR = 2


class Searcher:
    @staticmethod
    def search(num_list: list[int], value: int, algorithm: SimpleAlgorithm) -> int:
        result = -1
        match algorithm:
            case SimpleAlgorithm.LINEAR:
                result = Searcher._linear_search(num_list, value)
            case SimpleAlgorithm.SENTINEL_LINEAR:
                result = Searcher._sentinel_linear_search(num_list, value)
        return result


    @staticmethod
    def _linear_search(num_list: list[int], value: int) -> int:
        for current_pos in range(len(num_list)):
            if num_list[current_pos] == value:
                return current_pos
        return -1


    @staticmethod
    def _sentinel_linear_search(num_list: list[int], value: int) -> int:
        if len(num_list) == 0:
            return -1
        current_pos = 0
        last_pos = len(num_list) - 1
        last_item = num_list[last_pos]
        num_list[last_pos] = value
        while True:
            if num_list[current_pos] == value:
                break
            current_pos += 1
        num_list[last_pos] = last_item
        if current_pos != last_pos:
            return current_pos
        if last_item == value:
            return last_pos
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
        "Linear": [SimpleAlgorithm.LINEAR, 0],
        "SentinelLinear": [SimpleAlgorithm.SENTINEL_LINEAR, 0]
    }

    num_list = list(range(random.randint(0, base_size) + base_size))
    num_list = sorted(random.sample(num_list, k=len(num_list) // 2))

    longest_name_len = 0

    # =====
    # Run tests for all algorithms.

    for k, v in algorithms.items():
        algorithm = v[0]
        # NOTE: First do some basic tests.
        basic_tests = {
            0: [],
            1: [1],
            2: [1],
            3: [3, 4, 5],
            4: [3, 4, 5],
            5: [6, 8, 10],
            7: [6, 8, 10],
            9: [6, 8, 10],
            11: [6, 8, 10],
            10: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
            20: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
            30: [30, 30, 30, 30, 30],
            40: [38, 39, 40, 40, 40, 41, 42],
            50: [49, 50, 50, 50, 50, 50, 51, 52, 53, 54],
            60: [56, 57, 58, 59, 60, 60, 60, 60, 60, 61]
        }
        passed = True
        for value, basic_list in basic_tests.items():
            pos = basic_list.index(value) if value in basic_list else -1
            result = Searcher.search(basic_list, value=value, algorithm=algorithm)
            if result != pos:
                print(f"Basic tests failed for {algorithm.name}!")
                print(f"List: {basic_list}")
                print(f"Value: {value} @ {pos}")
                print(f"Result: {result}")
                passed = False
                break
        if not passed:
            break
        # NOTE: Prepare for and complete a set of timed tests, starting with values that can be found from the list.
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
                print("First set failed!")
                print(value, "!=", result)
                oopsie = True
                break
        if oopsie:
            break
        # NOTE: Move on to the next set of timed tests, where values are below the first index.
        for _ in range(iterations // 2 // 2):
            value = num_list[0] - 1
            target_pos = -1
            start = time.perf_counter_ns()
            result = Searcher.search(num_list, value=value, algorithm=algorithm)
            end = time.perf_counter_ns()
            elapsed_ns += (end - start)
            if target_pos != result:
                print("Second set failed!")
                print(value, "!=", result)
                oopsie = True
                break
        if oopsie:
            break
        # NOTE: Move on to the final set of timed tests, where values are above the last index.
        for _ in range(iterations // 2 // 2):
            value = num_list[-1] + 1
            target_pos = -1
            start = time.perf_counter_ns()
            result = Searcher.search(num_list, value=value, algorithm=algorithm)
            end = time.perf_counter_ns()
            elapsed_ns += (end - start)
            if target_pos != result:
                print("Final set failed!")
                print(value, "!=", result)
                oopsie = True
                break
        if oopsie:
            break
        algorithms[k][1] = elapsed_ns
        longest_name_len = max(len(k), longest_name_len)

    # =====
    # Show the output to the user.

    print(f"\nAverage time from ~{iterations} iterations of {len(num_list)} elements:")

    for k, v in algorithms.items():
        algorithm = k
        elapsed_ns = v[1]
        average_ns = elapsed_ns // iterations
        print(f"{algorithm.ljust(longest_name_len + 1, " ")}: {average_ns / 1_000}us")


if __name__ == "__main__":
    run()
