"""
Minimum Window Substring
Hard
Given two strings s and t, return the minimum window in s that contains all the characters in t. If no such window exists, return an empty string "".

Example:
Input: s = "ADOBECODEBANC", t = "ABC"
Output: "BANC"
Explanation: The minimum substring containing "A", "B", and "C" is "BANC".

Input: s = "a", t = "a"
Output: "a"

Input: s = "a", t = "aa"
Output: ""
Explanation: Since 'a' appears only once, but 't' requires two, there is no valid window.


def sliding_window_flexible_shortest(input):
    initialize window, ans
    left = 0
    for right in range(len(input)):
        append input[right] to window
        while valid(window):
            ans = min(ans, window)      # window is guaranteed to be valid here
            remove input[left] from window
            left += 1
    return ans


"""



from collections import Counter


def get_minimum_window(original: str, check: str) -> str:
    if not original or not check:
        return ""

    need = Counter(check)
    window: Counter[str] = Counter()

    required = len(need)
    formed = 0

    best_len = float("inf")
    best_bounds = (0, 0)

    left = 0
    for right, ch in enumerate(original):
        window[ch] += 1
        if ch in need and window[ch] == need[ch]:
            formed += 1

        while left <= right and formed == required:
            current_len = right - left + 1
            if current_len < best_len:
                best_len = current_len
                best_bounds = (left, right + 1)

            left_ch = original[left]
            window[left_ch] -= 1
            if left_ch in need and window[left_ch] < need[left_ch]:
                formed -= 1
            left += 1

    if best_len == float("inf"):
        return ""
    start, end = best_bounds
    return original[start:end]



if __name__ == "__main__":
    
    s = "ADOBECODEBANC"
    t = "ABC"

    res = get_minimum_window(s, t)
    print(res)
