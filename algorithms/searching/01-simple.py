"""
Simple searching algorithms: Linear and Sentinel Linear

Definitions separated by a forward slash are <AVERAGE / WORST>,
whereas definition declared in square brackets means specifically this implementation of it.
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

    base_size = 10_000
    if len(sys.argv) > 1 and sys.argv[1].isdigit() and int(sys.argv[1]) < 100_000:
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
        elapsed_ms = 0
        oopsie = False
        for _ in range(iterations // 2):
            value = random.choice(num_list)
            target_pos = num_list.index(value)
            start = time.perf_counter()
            result = Searcher.search(num_list, value=value, algorithm=algorithm)
            if target_pos != result:
                print("NOK!")
                print(value, "!=", result)
                oopsie = True
                break
            end = time.perf_counter()
            elapsed_ms += (end - start)
        if oopsie:
            break
        for _ in range(iterations // 2):
            value = -999
            target_pos = -1
            start = time.perf_counter()
            result = Searcher.search(num_list, value=value, algorithm=algorithm)
            if target_pos != result:
                print("NOK!")
                print(value, "!=", result)
                oopsie = True
                break
            end = time.perf_counter()
            elapsed_ms += (end - start)
        if oopsie:
            break
        algorithms[k][1] = elapsed_ms * 1_000_000
        longest_name_len = max(len(k), longest_name_len)

    # =====
    # Show the output to the user.

    print(f"\nAverage time for ~{iterations} iterations of {len(num_list)} elements:")

    for k, v in algorithms.items():
        algorithm = k
        elapsed_us = v[1]
        average_us = elapsed_us // iterations
        print(f"{algorithm.ljust(longest_name_len + 1, " ")}: {average_us}us") # ({average_us // 1_000}ms)")


if __name__ == "__main__":
    run()
