public class CarPooling {
    /**
     * @param trips    [passengers, from, to]
     * @param capacity seat count
     * @return         true iff all trips fit
     */
    public boolean carPooling(int[][] trips, int capacity) {
        int[] diff = new int[1001];

        for (int[] trip : trips) {
            diff[trip[1]] += trip[0];
            diff[trip[2]] -= trip[0];
        }

        int onBoard = 0;

        for (int p : diff) {
            onBoard += p;
            if (onBoard > capacity) return false;
        }

        return true;
    }
}
