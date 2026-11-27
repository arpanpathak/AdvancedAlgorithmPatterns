#include <cstdint>

class FirstBadVersion {
    /* Stub of the LeetCode API. In the real problem this is provided. */
    bool isBadVersion(int version) { return version >= 3; }

public:
    /**
     * @param n the total number of versions, numbered 1..n
     * @return  the first version that is bad (isBadVersion returns true)
     */
    int firstBadVersion(int n) {
        int start = 1, end = n;

        while (start < end) {
            int mid = start + (end - start) / 2;
            if (isBadVersion(mid)) {
                end = mid;
            } else {
                start = mid + 1;
            }
        }

        return start;
    }
};
