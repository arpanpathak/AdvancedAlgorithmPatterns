LESS20 = ["", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten",
          "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen",
          "Seventeen", "Eighteen", "Nineteen"]
TENS = ["", "", "Twenty", "Thirty", "Forty", "Fifty", "Sixty", "Seventy", "Eighty", "Ninety"]
THOUSANDS = ["", "Thousand", "Million", "Billion"]

def number_to_words(num: int) -> str:
    """
    @param num: non-negative integer
    @return:    English words representation
    """
    def dfs(n: int) -> str:
        if n == 0:
            return ""
        if n < 20:
            return LESS20[n]
        if n < 100:
            return (TENS[n // 10] + " " + LESS20[n % 10]).strip()

        return (LESS20[n // 100] + " Hundred " + dfs(n % 100)).strip()

    if num == 0:
        return "Zero"

    result = []
    i = 0

    while num > 0:
        if num % 1000 != 0:
            result.insert(0, dfs(num % 1000) + " " + THOUSANDS[i])
        num //= 1000
        i += 1

    return " ".join(result).strip()
