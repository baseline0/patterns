"""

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

            def container_with_most_water(height: list[int]) -> int:
    left = 0
    right = len(height) - 1
    max_area = 0
    while left < right:
        current_area = (right - left) * min(height[left], height[right])
        max_area = max(max_area, current_area)
        if height[left] < height[right]:
            left += 1
        else:
            right -= 1
    return max_area


"""

def container_with_most_water(arr: list[int]) -> int:
    left = 0
    right = len(arr) - 1

    most_water = 0

    def check_water_containment_condition(left_value, right_value):
        return left_value < right_value

    def calculate_water_volume(left_value, right_value):
        width = right - left
        height = min(left_value, right_value)
        area = width * height
        return area

    while left < right:
        # Process current elements
        current = calculate_water_volume(arr[left], arr[right])
        most_water = max(most_water, current)

        # Update pointers based on condition
        if check_water_containment_condition(arr[left], arr[right]):
            left += 1
        else:
            right -= 1


    return most_water

if __name__ == "__main__":

    height = [1,8,6,2,5,4,8,3,7]
    # Output: 49
    # Explanation: The best container is formed between the second (height = 8) and last (height = 7) vertical lines, 
    # storing 49 units of water.

    res = container_with_most_water(height)
    print(res)
