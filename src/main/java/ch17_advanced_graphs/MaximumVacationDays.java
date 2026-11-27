import java.util.*;

public class MaximumVacationDays {
    private int[][] flights, days;
    private int[][] memo;

    private int solve(int city, int week) {
        if (week == days[0].length) return 0;
        if (memo[city][week] != -1) return memo[city][week];

        int best = 0;

        for (int next = 0; next < flights.length; next++) {
            if (city == next || flights[city][next] == 1) {
                best = Math.max(best, days[next][week] + solve(next, week + 1));
            }
        }

        return memo[city][week] = best;
    }

    /**
     * @param flights adjacency matrix
     * @param days    days[city][week]
     * @return        max vacation days
     */
    public int maxVacationDays(int[][] flights, int[][] days) {
        this.flights = flights;
        this.days = days;
        memo = new int[flights.length][days[0].length];

        for (int[] row : memo) Arrays.fill(row, -1);
        return solve(0, 0);
    }
}
