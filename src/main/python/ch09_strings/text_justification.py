def full_justify(words: list[str], max_width: int) -> list[str]:
    """
    @param words:    words to format
    @param max_width: line width
    @return:          justified lines
    """
    def justify(words, length, last=False):
        spaces = max_width - length
        gaps = len(words) - 1

        if last or gaps == 0:
            joined = " ".join(words)
            return joined + " " * (max_width - len(joined))

        base, extra = divmod(spaces, gaps)
        result = []

        for i, word in enumerate(words):
            result.append(word)
            if i < gaps:
                result.append(" " * (base + (1 if i < extra else 0)))

        return "".join(result)

    result = []
    line, length = [], 0

    for word in words:
        if length + len(word) + len(line) > max_width:
            result.append(justify(line, length))
            line, length = [], 0
        line.append(word)
        length += len(word)

    result.append(justify(line, length, last=True))
    return result
