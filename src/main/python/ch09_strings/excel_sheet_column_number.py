def title_to_number(column_title: str) -> int:
    """
    @param column_title: column title
    @return:             column number
    """
    result = 0

    for ch in column_title:
        result = result * 26 + (ord(ch) - ord("A") + 1)

    return result
