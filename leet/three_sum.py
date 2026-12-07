"""


3Sum
Medium
Given an integer array nums, return all unique triplets [nums[i], nums[j], nums[k]] such that 
i != j != k and nums[i] + nums[j] + nums[k] == 0. The solution set must not contain duplicate triplets.


def two_pointers_opposite(arr):
    left, right = 0, len(arr) - 1
    while left < right:
        # Process current elements
        current = process(arr[left], arr[right])
        
        # Update pointers based on condition
        if condition(arr[left], arr[right]):
            left += 1
        else:
            right -= 1

            
-- 
def triplets_with_sum_0(nums: list[int]) -> list[list[int]]:
    # This stores how many numbers of each kind is in the list
    num_count = Counter(nums)
    # This stores all unique numbers in "nums", sorted
    unique_nums = sorted(num_count.keys())
    # Stores a list of triplets that is the return value
    res_list = []
    # "i" is the first, and slow pointer, pointing towards the first value of the triplets.
    for i, first_num in enumerate(unique_nums):
        # Subtract the count by 1 so it can't be used by the second or third pointer
        num_count[first_num] -= 1
        # "j" is the second pointer that moves forward, pointing towards the second value
        # of the triplets
        # With that, we can easily get the value of the third pointer
        # Because we are using a map, we can easily get whether there is a number
        # for the third pointer and whether it hasn't been used up yet
        for j in range(i, len(unique_nums)):
            second_num = unique_nums[j]
            third_num = -first_num - second_num
            # Inner loop ends if the third number is smaller than the second
            if third_num < second_num:
                break
            # If the number is used up by the first one, we can't assign it to the second
            # one, go to the next one
            if num_count[second_num] <= 0:
                continue
            num_count[second_num] -= 1
            # If the number is used up by the previous ones, or if it doesn't exist,
            # go to the next one and reset counter
            if num_count.get(third_num, 0) <= 0:
                num_count[second_num] += 1
                continue
            # Otherwise, add the triplet to the result
            res_list.append([first_num, second_num, third_num])
            num_count[second_num] += 1
        num_count[first_num] += 1
    return res_list


"""

def triplets_with_sum_0(nums: list[int]) -> list[list[int]]:
    nums.sort()
    result: list[list[int]] = []
    n = len(nums)

    for i in range(n - 2):
        if i > 0 and nums[i] == nums[i - 1]:
            continue

        left, right = i + 1, n - 1

        while left < right:
            current_sum = nums[i] + nums[left] + nums[right]

            if current_sum == 0:
                result.append([nums[i], nums[left], nums[right]])
                left += 1
                right -= 1

                while left < right and nums[left] == nums[left - 1]:
                    left += 1
                while left < right and nums[right] == nums[right + 1]:
                    right -= 1
            elif current_sum < 0:
                left += 1
            else:
                right -= 1

    return result


if __name__ == "__main__":

    nums = [-1,0,1,2,-1,-4]
    # Output: [[-1,-1,2],[-1,0,1]]
    # Explanation: The unique triplets that sum to zero are [-1, -1, 2] and [-1, 0, 1].

    res = triplets_with_sum_0(nums)
    for row in res:
        print(" ".join(map(str, row)))

