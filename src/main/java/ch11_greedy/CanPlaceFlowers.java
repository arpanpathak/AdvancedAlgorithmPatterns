public class CanPlaceFlowers {
    /**
     * @param flowerbed 0=empty, 1=planted
     * @param n          flowers to plant
     * @return          true iff n flowers can be planted non-adjacently
     */
    public boolean canPlaceFlowers(int[] flowerbed, int n) {
        int planted = 0;

        for (int i = 0; i < flowerbed.length; i++) {
            boolean left = i == 0 || flowerbed[i - 1] == 0;
            boolean right = i == flowerbed.length - 1 || flowerbed[i + 1] == 0;

            if (flowerbed[i] == 0 && left && right) {
                planted++;
                flowerbed[i] = 1;            // plant: block the neighbors
            }
            if (planted >= n) return true;   // early exit
        }

        return false;
    }
}
