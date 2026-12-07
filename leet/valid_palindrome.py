"""

def is_palindrome(s: str) -> bool:
    left, right = 0, len(s) - 1

    while left < right:
        while left < right and not s[left].isalnum():
            left += 1
        while left < right and not s[right].isalnum():
            right -= 1

        if s[left].lower() != s[right].lower():
            return False

        left += 1
        right -= 1

    return True


if __name__ == "__main__":
    test_cases = [
        ("Do geese see God", True),
        ("A man, a plan, a canal: Panama", True),
        ("race a car", False),
        ("", True),
        (".,", True),
    ]
    for text, expected in test_cases:
        actual = is_palindrome(text)
        assert actual == expected, f"Failed for {text!r}: got {actual}, expected {expected}"
    print("All test cases passed.")
"""



def is_palindrome(s: str) -> bool:

    left, right = 0, len(s) - 1
    while left < right:
        while left < right and not s[left].isalnum():
            left += 1
        while left < right and not s[right].isalnum():
            right -= 1

        if s[left].lower() != s[right].lower():
            return False

        left += 1
        right -= 1

    return True

if __name__ == "__main__":
    s = "Do geese see God"
    res = is_palindrome(s)
    print("true" if res else "false")
