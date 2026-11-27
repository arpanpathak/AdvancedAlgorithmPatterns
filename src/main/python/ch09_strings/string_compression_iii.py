def compressed_string(word: str) -> str:
    """
    @param word: input string
    @return:     9-capped run-length encoding
    """
    result = []
    i = 0

    while i < len(word):
        ch = word[i]
        count = 0

        while i < len(word) and word[i] == ch and count < 9:
            i += 1
            count += 1

        result.append(f"{count}{ch}")

    return "".join(result)
