#include <queue>
#include <string>
#include <unordered_set>
#include <vector>

class MinimumGeneticMutations {
public:
    /**
     * @param startGene starting gene string
     * @param endGene   target gene string
     * @param bank      valid gene strings
     * @return          min mutations, or -1
     */
    int minMutation(std::string startGene, std::string endGene, std::vector<std::string>& bank) {
        const char bases[4] = {'A', 'C', 'G', 'T'};
        std::unordered_set<std::string> geneBank(bank.begin(), bank.end());
        if (!geneBank.count(endGene)) return -1;

        std::queue<std::string> queue;
        queue.push(startGene);
        int mutations = 0;

        while (!queue.empty()) {
            mutations++;
            int size = queue.size();             // one level = one mutation

            for (int s = 0; s < size; s++) {
                std::string gene = queue.front(); queue.pop();

                for (int i = 0; i < 8; i++) {
                    for (char base : bases) {
                        if (base != gene[i]) {
                            char saved = gene[i];
                            gene[i] = base;
                            std::string next = gene;
                            gene[i] = saved;     // restore

                            if (geneBank.erase(next)) {   // visited on removal
                                if (next == endGene) return mutations;
                                queue.push(next);
                            }
                        }
                    }
                }
            }
        }

        return -1;
    }
};
