"""

def sliding_window_flexible_longest(input):
    initialize window, ans
    left = 0
    for right in range(len(input)):
        append input[right] to window
        while invalid(window):        # update left until window is valid again
            remove input[left] from window
            left += 1
        ans = max(ans, window)        # window is guaranteed to be valid here
    return ans


Longest Substring Without Repeating Characters
Medium
Given a string s, find the length of the longest substring without repeating characters.

def longest_substring_without_repeating_characters(s: str) -> int:
    longest = 0
    l = 0
    window = set()
    for r in range(len(s)):
        while s[r] in window:
            window.remove(s[l])
            l += 1
        window.add(s[r])
        longest = max(longest, r - l + 1)
    return longest


"""

def longest_substring_without_repeating_characters(s: str) -> int:

    max_length = 0
    left = 0 

    for right in range(len(s)):
        while s[right] in s[left:right]:
            left += 1
        max_length = max(max_length, right - left + 1)

    return max_length


if __name__ == "__main__":

    s = "abcabcbb"
    # Output: 3
    # Explanation: The answer is "abc", with the length of 3.

    res = longest_substring_without_repeating_characters(s)
    print(res)



