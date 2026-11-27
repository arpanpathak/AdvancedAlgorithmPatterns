import heapq
import math
import random

def weighted_reservoir_sample(stream, k: int) -> list[str]:
    """
    @param stream: events as (item, weight)
    @param k:      reservoir size
    @return:       the sampled items
    """
    reservoir = []          # min-heap of (-key, item): keeps the k LARGEST keys

    for item, weight in stream:
        key = random.random() ** (1.0 / weight)      # K_i = U^(1/w)

        if len(reservoir) < k:
            heapq.heappush(reservoir, (-key, item))  # fill the reservoir
        elif key > -reservoir[0][0]:                 # beat the threshold (min key)
            heapq.heapreplace(reservoir, (-key, item))   # evict weakest, admit

    return [item for _, item in reservoir]
