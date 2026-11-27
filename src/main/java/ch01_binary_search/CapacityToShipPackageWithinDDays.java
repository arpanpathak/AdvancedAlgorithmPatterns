public class CapacityToShipPackageWithinDDays {
    /**
     * @param weights the weight of each package, in shipping order
     * @param days    the number of days available to ship everything
     * @return        the minimum capacity C such that all packages ship within `days` days
     */
    public int shipWithinDays(int[] weights, int days) {
        int sum = 0, max = 0;

        for (int w : weights) {
            sum += w;
            max = Math.max(max, w);
        }

        int left = max, right = sum;

        while (left < right) {
            int mid = left + (right - left) / 2;
            if (feasible(weights, mid, days)) right = mid;   // feasible -> smaller capacity
            else left = mid + 1;                              // infeasible -> more capacity
        }

        return left;
    }

    /**
     * @param weights  the packages in order
     * @param capacity the candidate ship capacity to test
     * @param days     the day budget
     * @return         true iff a greedy day-packer fits all packages into <= `days` days
     */
    private boolean feasible(int[] weights, int capacity, int days) {
        int daysNeeded = 1, currentLoad = 0;

        for (int w : weights) {
            currentLoad += w;
            if (currentLoad > capacity) {
                daysNeeded++;
                currentLoad = w;
            }
        }

        return daysNeeded <= days;
    }
}
