import java.util.*;

public class MinimumGeneticMutations {
    /**
     * @param startGene starting gene string
     * @param endGene   target gene string
     * @param bank      valid gene strings
     * @return          min mutations, or -1
     */
    public int minMutation(String startGene, String endGene, String[] bank) {
        char[] bases = {'A', 'C', 'G', 'T'};
        Set<String> geneBank = new HashSet<>(Arrays.asList(bank));
        if (!geneBank.contains(endGene)) return -1;

        Queue<String> queue = new LinkedList<>();
        queue.offer(startGene);
        int mutations = 0;

        while (!queue.isEmpty()) {
            mutations++;
            int size = queue.size();             // one level = one mutation

            for (int s = 0; s < size; s++) {
                String gene = queue.poll();
                char[] arr = gene.toCharArray();

                for (int i = 0; i < 8; i++) {
                    for (char base : bases) {
                        if (base != arr[i]) {
                            char saved = arr[i];
                            arr[i] = base;
                            String next = new String(arr);
                            arr[i] = saved;      // restore

                            if (geneBank.remove(next)) {   // visited on removal
                                if (next.equals(endGene)) return mutations;
                                queue.offer(next);
                            }
                        }
                    }
                }
            }
        }

        return -1;
    }
}
