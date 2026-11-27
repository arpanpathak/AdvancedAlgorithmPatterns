class Trie:
    def __init__(self):
        self.children = [None, None]         # bit 0, bit 1

def find_maximum_xor(nums: list[int]) -> int:
    """
    @param nums: input array
    @return:     maximum XOR of any two elements
    """
    root = Trie()

    for num in nums:                         # build: MSB first
        node = root

        for i in range(31, -1, -1):
            bit = (num >> i) & 1
            if not node.children[bit]:
                node.children[bit] = Trie()
            node = node.children[bit]

    best = 0

    for num in nums:                         # query: prefer the opposite bit
        node = root
        cur = 0

        for i in range(31, -1, -1):
            bit = (num >> i) & 1
            if node.children[bit ^ 1]:       # opposite exists: take it
                cur |= 1 << i
                node = node.children[bit ^ 1]
            else:
                node = node.children[bit]
        best = max(best, cur)

    return best
