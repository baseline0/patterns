"""

Longest Repeating Character Replacement
Medium
You are given a string s and an integer k. You can choose any character of the string and change it to any other uppercase English character. You can perform this operation at most k times. Return the length of the longest substring containing the same letter you can get after performing the above operations.

Example:
Input: s = "ABAB", k = 2
Output: 4
Explanation: Replace the two 'A's with two 'B's or vice versa.

Input: s = "AABABBA", k = 1
Output: 4
Explanation: Replace the one 'A' in the middle with 'B' and form "AABBBBA". The substring "BBBB" has the longest repeating letters, which is 4.

Input: s = "AAAA", k = 2
Output: 4
Explanation: The string is already all 'A's, so no replacements are needed


def longest_repeating_character_replacement(s: str, k: int) -> int:
    max_freq = 0
    max_len = 0
    left = 0
    freq = [0] * 26

    for right in range(len(s)):
        freq[ord(s[right]) - ord('A')] += 1
        max_freq = max(max_freq, freq[ord(s[right]) - ord('A')])

        if (right - left + 1) - max_freq > k:
            freq[ord(s[left]) - ord('A')] -= 1
            left += 1

        max_len = max(max_len, right - left + 1)

    return max_len

    
def longest_repeating_character_replacement(s: str, k: int) -> int:
    counts: dict[str, int] = {}
    left = 0
    max_freq = 0
    best_window = 0

    for right, ch in enumerate(s):
        counts[ch] = counts.get(ch, 0) + 1
        max_freq = max(max_freq, counts[ch])

        while (right - left + 1) - max_freq > k:
            left_ch = s[left]
            counts[left_ch] -= 1
            left += 1

        best_window = max(best_window, right - left + 1)

    return best_window

"""

from collections import Counter


def longest_repeating_character_replacement(s: str, k: int) -> int:
    if not s:
        return 0

    if len(set(s)) == 1:
        return len(s)

    count: Counter[str] = Counter()
    left = 0
    max_freq = 0
    best_len = 0

    for right, ch in enumerate(s):
        count[ch] += 1
        max_freq = max(max_freq, count[ch])

        while (right - left + 1) - max_freq > k:
            count[s[left]] -= 1
            left += 1

        best_len = max(best_len, right - left + 1)

    return best_len



if __name__ == "__main__":

    s = "AABABBA"
    k = 1
    # Output: 4


    res = longest_repeating_character_replacement(s, k)
    print(res)


