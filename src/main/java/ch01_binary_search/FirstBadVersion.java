public class FirstBadVersion {
    /* Stub of the LeetCode API. In the real problem this is provided. */
    private boolean isBadVersion(int version) { return version >= 3; }

    /**
     * @param n the total number of versions, numbered 1..n
     * @return  the first version that is bad (isBadVersion returns true)
     */
    public int firstBadVersion(int n) {
        int start = 1, end = n;

        while (start < end) {
            int mid = start + (end - start) / 2;   // overflow-safe midpoint
            if (isBadVersion(mid)) {
                end = mid;                        // mid is bad -> first bad is at or before mid
            } else {
                start = mid + 1;                  // mid is good -> first bad is strictly after mid
            }
        }

        return start;
    }
}
