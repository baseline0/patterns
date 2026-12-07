"""
Given an integer array nums and an integer k, return the k most frequent elements. You may return the answer in any order.

from collections import Counter
import heapq

def top_k_frequent(nums: list[int], k: int) -> list[int]:
    counts = Counter(nums)
    return heapq.nlargest(k, counts.keys(), key=counts.get)

    heapq.heapify.nums()
    peek = nums[0]
    smallest = heapq.heappop(nums)

"""

from collections import Counter
import heapq 

def top_k_frequent_elements(nums: list[int], k: int) -> list[int]:

    counts = Counter(nums)
    # print(f"counts = {counts}")

    # Keep a min-heap of the top k (frequency, num) pairs — O(n log k)
    min_heap = []
    # for num, freq in counts.items():
    #     heapq.heappush(min_heap, (freq, num))
    #     if len(min_heap) > k:
    #         heapq.heappop(min_heap)  # Evicts the item with the lowest frequency

    for num, freq in counts.items():
        if len(min_heap) < k:
            heapq.heappush(min_heap, (freq, num))
        else:
            heapq.heappushpop(min_heap, (freq, num))

            
    # 3. Extract the numbers from the heap — O(k)
    return [num for _freq, num in min_heap]


if __name__ == "__main__":

    nums = [1,1,1,2,2,3]
    k = 2
    # Output: [1,2]
    # Explanation: The two most frequent elements are 1 and 2.

    res = top_k_frequent_elements(nums, k)
    # print(" ".join(map(str, res)))
    print(res)

# Input: nums = [1], k = 1
# Output: [1]
# Explanation: The most frequent element is 1.

# Input: nums = [1,1,1,2,2,2,3,3,3], k = 3
# Output: [1,2,3]
# Explanation: All elements appear the same number of times,


"""
import sys
from collections import Counter
import heapq

def top_k_frequent_elements(nums: list[int], k: int) -> list[int]:
    counts = Counter(nums)  # Preserves first-appearance order in Python 3.7+
    min_heap = []

    for idx, (num, freq) in enumerate(counts.items()):
        # Push -idx so ties in frequency evict elements that appeared LATER
        heapq.heappush(min_heap, (freq, -idx, num))
        if len(min_heap) > k:
            heapq.heappop(min_heap)

    # Sort by frequency descending (-freq), then first-appearance order ascending (-neg_idx)
    min_heap.sort(key=lambda item: (-item[0], -item[1]))
    return [num for _freq, _neg_idx, num in min_heap]

if __name__ == "__main__":
    tokens = sys.stdin.read().split()
    if tokens:
        nums = [int(x) for x in tokens[:-1]]
        k = int(tokens[-1])
        res = top_k_frequent_elements(nums, k)
        print(" ".join(map(str, res)))


"""