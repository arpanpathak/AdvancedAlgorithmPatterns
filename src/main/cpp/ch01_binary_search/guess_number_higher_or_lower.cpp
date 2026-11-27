class GuessNumberHigherOrLower {
    /* Stub of the LeetCode API. */
    int guess(int num) { return (6 < num) - (6 > num); }  // secret = 6

public:
    /**
     * @param n the upper bound of the secret range [1, n]
     * @return  the secret number
     */
    int guessNumber(int n) {
        int start = 1, end = n;

        while (start <= end) {
            int mid = start + (end - start) / 2;
            int distance = guess(mid);
            if (distance == 0) return mid;
            if (distance < 0) end = mid - 1;
            else start = mid + 1;
        }

        return -1;
    }
};
