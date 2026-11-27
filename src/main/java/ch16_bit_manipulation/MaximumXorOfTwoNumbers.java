public class MaximumXorOfTwoNumbers {
    private static class Trie {
        Trie[] children = new Trie[2];               // bit 0, bit 1
    }

    /**
     * @param nums input array
     * @return     maximum XOR of any two elements
     */
    public int findMaximumXOR(int[] nums) {
        Trie root = new Trie();

        for (int num : nums) {                       // build: MSB first
            Trie node = root;

            for (int i = 31; i >= 0; i--) {
                int bit = (num >>> i) & 1;
                if (node.children[bit] == null) node.children[bit] = new Trie();
                node = node.children[bit];
            }
        }

        int max = 0;

        for (int num : nums) {                       // query: prefer the opposite bit
            Trie node = root;
            int cur = 0;

            for (int i = 31; i >= 0; i--) {
                int bit = (num >>> i) & 1;
                if (node.children[bit ^ 1] != null) {   // opposite exists: take it
                    cur |= (1 << i);
                    node = node.children[bit ^ 1];
                } else {
                    node = node.children[bit];
                }
            }
            max = Math.max(max, cur);
        }

        return max;
    }
}
