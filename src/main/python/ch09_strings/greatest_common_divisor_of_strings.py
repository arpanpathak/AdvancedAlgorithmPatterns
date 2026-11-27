import math

def gcd_of_strings(str1: str, str2: str) -> str:
    """
    @param str1: first string
    @param str2: second string
    @return:     largest common divisor string
    """
    if str1 + str2 != str2 + str1:
        return ""

    return str1[: math.gcd(len(str1), len(str2))]
