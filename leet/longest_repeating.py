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

"""



def longest_repeating_character_replacement(s: str, k: int) -> int:
 
if __name__ == "__main__":
    s = input()
    k = int(input())
    res = longest_repeating_character_replacement(s, k)
    print(res)


