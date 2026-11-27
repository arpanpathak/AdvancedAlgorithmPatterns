from collections import deque

def min_mutation(start_gene: str, end_gene: str, bank: list[str]) -> int:
    """
    @param start_gene: starting gene string
    @param end_gene:   target gene string
    @param bank:       valid gene strings
    @return:           min mutations, or -1
    """
    bases = "ACGT"
    gene_bank = set(bank)
    if end_gene not in gene_bank:
        return -1

    queue = deque([start_gene])
    mutations = 0

    while queue:
        mutations += 1

        for _ in range(len(queue)):          # one level = one mutation
            gene = queue.popleft()

            for i in range(8):
                for base in bases:
                    if base != gene[i]:
                        nxt = gene[:i] + base + gene[i + 1:]
                        if nxt in gene_bank:   # valid mutation, not yet used
                            if nxt == end_gene:
                                return mutations
                            gene_bank.remove(nxt)   # visited on removal
                            queue.append(nxt)

    return -1
