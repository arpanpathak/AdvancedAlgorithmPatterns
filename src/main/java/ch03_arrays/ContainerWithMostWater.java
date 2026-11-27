public class ContainerWithMostWater {
    /**
     * @param height wall heights
     * @return      maximum water a pair of walls can hold
     */
    public int maxArea(int[] height) {
        int start = 0, end = height.length - 1, best = 0;

        while (start < end) {
            best = Math.max(best, Math.min(height[start], height[end]) * (end - start));

            if (height[start] <= height[end]) start++;   // move the shorter wall
            else end--;
        }

        return best;
    }
}
