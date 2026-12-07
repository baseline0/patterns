"""
from collections import defaultdict

def group_anagrams(strs: list[str]) -> list[list[str]]:
    group_map = defaultdict(list)

    for item in strs:
        sorted_item = "".join(sorted(item))
        group_map[sorted_item].append(item)

    return list(group_map.values())
"""

def group_anagrams(strs: list[str]) -> list[list[str]]:

    group_map = {}

    for item in strs:
        sorted_item = "".join(sorted(item))
        if sorted_item in group_map:
            group_map[sorted_item].append(item)
        else:
            group_map[sorted_item] = [item]

        print(f"item = {item} -> {sorted_item}" )

    return list(group_map.values())

if __name__ == "__main__":
    strs = ["eat","tea","tan","ate","nat","bat"]
    # Output: [["bat"],["nat","tan"],["ate","eat","tea"]]
    # Explanation: Words with the same characters (sorted) belong to the same group.

    res = group_anagrams(strs)
    print(res)
    for row in sorted(map(sorted, res)):
        print(" ".join(row))

