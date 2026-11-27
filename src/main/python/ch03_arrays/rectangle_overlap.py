def is_rectangle_overlap(rec1: list[int], rec2: list[int]) -> bool:
    """
    @param rec1: [x1, y1, x2, y2]
    @param rec2: [x1, y1, x2, y2]
    @return:     true iff positive-area overlap
    """
    return rec1[0] < rec2[2] and rec2[0] < rec1[2] and \
           rec1[1] < rec2[3] and rec2[1] < rec1[3]
