from typing import Optional

def second_greatest_number(digits: list[int]) -> Optional[int]:
    digits = sorted(digits, reverse=True)

    for i in range(len(digits) - 1, 0, -1):
        if digits[i] < digits[i - 1]:
            digits[i], digits[i - 1] = digits[i - 1], digits[i]
            value = 0

            for d in digits:
                value = value * 10 + d

            return value

    return None
