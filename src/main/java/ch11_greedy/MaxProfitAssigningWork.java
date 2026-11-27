import java.util.*;

public class MaxProfitAssigningWork {
    /**
     * @param difficulty task difficulties
     * @param profit     task profits
     * @param worker     worker abilities
     * @return           max total profit
     */
    public int maxProfitAssignment(int[] difficulty, int[] profit, int[] worker) {
        int n = difficulty.length;
        int[][] tasks = new int[n][2];

        for (int i = 0; i < n; i++) { tasks[i][0] = difficulty[i]; tasks[i][1] = profit[i]; }
        Arrays.sort(tasks, (a, b) -> a[0] - b[0]);
        Arrays.sort(worker);

        int idx = 0, best = 0, total = 0;

        for (int ability : worker) {
            while (idx < n && tasks[idx][0] <= ability) {
                best = Math.max(best, tasks[idx][1]);
                idx++;
            }
            total += best;
        }

        return total;
    }
}
