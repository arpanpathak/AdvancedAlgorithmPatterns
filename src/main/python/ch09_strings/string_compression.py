def compress(chars: list[str]) -> int:
    """
    @param chars: character array
    @return:      compressed length (chars mutated in place)
    """
    write = i = 0

    while i < len(chars):
        ch = chars[i]
        count = 0

        while i < len(chars) and chars[i] == ch:
            i += 1
            count += 1

        chars[write] = ch
        write += 1
        if count > 1:
            for d in str(count):
                chars[write] = d
                write += 1

    return write
