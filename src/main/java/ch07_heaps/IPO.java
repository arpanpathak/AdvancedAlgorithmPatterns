import java.util.*;

public class IPO {
    /**
     * @param k       max number of projects
     * @param w       starting capital
     * @param profits profit[i] for project i
     * @param capital capital[i] required by project i
     * @return        maximum capital after at most k projects
     */
    public int findMaximizedCapital(int k, int w, int[] profits, int[] capital) {
        int n = profits.length;
        int[][] projects = new int[n][2];               // {capital, profit}

        for (int i = 0; i < n; i++) { projects[i][0] = capital[i]; projects[i][1] = profits[i]; }
        Arrays.sort(projects, Comparator.comparingInt(p -> p[0]));   // gate: by capital

        PriorityQueue<Integer> maxHeap = new PriorityQueue<>(Collections.reverseOrder());
        int current = w, i = 0;

        while (k-- > 0) {
            while (i < n && projects[i][0] <= current) {
                maxHeap.offer(projects[i++][1]);        // newly affordable -> heap
            }
            if (maxHeap.isEmpty()) break;               // nothing affordable: stop
            current += maxHeap.poll();                  // most profitable affordable
        }

        return current;
    }
}
