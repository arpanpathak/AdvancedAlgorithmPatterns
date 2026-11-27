#include <vector>

class MaximumXorOfTwoNumbers {
    struct Trie {
        Trie* children[2] = {nullptr, nullptr};
    };

public:
    /**
     * @param nums input array
     * @return     maximum XOR of any two elements
     */
    int findMaximumXOR(std::vector<int>& nums) {
        Trie* root = new Trie();

        for (int num : nums) {                       // build: MSB first
            Trie* node = root;

            for (int i = 31; i >= 0; i--) {
                int bit = (num >> i) & 1;
                if (!node->children[bit]) node->children[bit] = new Trie();
                node = node->children[bit];
            }
        }

        int max = 0;

        for (int num : nums) {                       // query: prefer the opposite bit
            Trie* node = root;
            int cur = 0;

            for (int i = 31; i >= 0; i--) {
                int bit = (num >> i) & 1;
                if (node->children[bit ^ 1]) {       // opposite exists: take it
                    cur |= (1 << i);
                    node = node->children[bit ^ 1];
                } else {
                    node = node->children[bit];
                }
            }
            max = std::max(max, cur);
        }

        return max;
    }
};
