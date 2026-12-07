"""
Longest Consecutive Sequence
Medium
Given an unsorted array of integers nums, return the length of the longest consecutive elements sequence.

You must write an algorithm that runs in O(n) time.
"""

def longest_consecutive_sequence(nums: list[int]) -> int:
    num_set = set(nums)
    longest = 0

    for num in num_set:
        # Only start counting if `num` is the beginning of a sequence
        if (num - 1) not in num_set:
            curr = num
            streak = 1

            while (curr + 1) in num_set:
                curr += 1
                streak += 1

            longest = max(longest, streak)

    return longest

if __name__ == "__main__":

    nums = [100,4,200,1,3,2]
    # Output: 4
    # Explanation: The longest consecutive elements sequence is [1, 2, 3, 4]. Therefore its length is 4.

    # nums = [int(x) for x in input().split()]
    res = longest_consecutive_sequence(nums)
    print(res)
