public class RescheduleMeetingsForMaximumFreeTime {
    /**
     * @param eventTime day length
     * @param k         movable meetings
     * @param startTime meeting starts
     * @param endTime   meeting ends
     * @return          max contiguous free time
     */
    public int maxFreeTime(int eventTime, int k, int[] startTime, int[] endTime) {
        int n = startTime.length;
        int[] gaps = new int[n + 1];

        gaps[0] = startTime[0];

        for (int i = 1; i < n; i++) gaps[i] = startTime[i] - endTime[i - 1];
        gaps[n] = eventTime - endTime[n - 1];

        int window = 0;

        for (int i = 0; i <= k; i++) window += gaps[i];

        int best = window;

        for (int i = k + 1; i < gaps.length; i++) {
            window += gaps[i] - gaps[i - k - 1];
            best = Math.max(best, window);
        }

        return best;
    }
}
