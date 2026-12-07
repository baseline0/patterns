"""

Trapping Rain Water
Hard
Given an array height where height[i] represents the elevation at index i, compute how much water can be trapped after raining.

Example:
Input: height = [0,1,0,2,1,0,1,3,2,1,2,1]
Output: 6
Explanation: The trapped water is illustrated by

def trapping_rain_water(elevations: list[int]) -> int:
    if len(elevations) < 3:
        return 0
    left, right = 0, len(elevations) - 1
    max_left, max_right = elevations[left], elevations[right]
    total_water = 0
    while left < right:
        if max_left <= max_right:
            left += 1
            max_left = max(max_left, elevations[left])
            total_water += max_left - elevations[left]
        else:
            right -= 1
            max_right = max(max_right, elevations[right])
            total_water += max_right - elevations[right]
    return total_water



"""


def trapping_rain_water(elevations: list[int]) -> int:

    left = 0
    right = len(elevations) - 1
    left_max = 0
    right_max = 0
    water_trapped = 0

    while left < right:
        if elevations[left] < elevations[right]:
            if elevations[left] >= left_max:
                left_max = elevations[left]
            else:
                water_trapped += left_max - elevations[left]
            left += 1
        else:
            if elevations[right] >= right_max:
                right_max = elevations[right]
            else:
                water_trapped += right_max - elevations[right]
            right -= 1

    return water_trapped

if __name__ == "__main__":
    height = [0,1,0,2,1,0,1,3,2,1,2,1]
    # Output: 6
    res = trapping_rain_water(height)
    print(res)




