def find_closest_elements_heap(arr: list[int], k: int, x: int) -> list[int]:
    """
    @param arr: the array (sorted or not) to search in
    @param k:   the number of closest elements to return
    @param x:   the target value to be close to
    @return:    the k closest elements, in sorted order
    """
    import heapq
    heap: list[tuple[int, int]] = []            # max-heap keyed by (-distance, -value)

    for element in arr:
        heapq.heappush(heap, (-abs(element - x), -element))
        if len(heap) > k:
            heapq.heappop(heap)                 # evict the worst

    return sorted(-neg_value for _, neg_value in heap)
