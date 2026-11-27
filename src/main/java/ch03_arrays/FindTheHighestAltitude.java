public class FindTheHighestAltitude {
    /**
     * @param gain altitude changes
     * @return     highest altitude reached
     */
    public int largestAltitude(int[] gain) {
        int current = 0, highest = 0;

        for (int g : gain) {
            current += g;
            highest = Math.max(highest, current);
        }

        return highest;
    }
}
