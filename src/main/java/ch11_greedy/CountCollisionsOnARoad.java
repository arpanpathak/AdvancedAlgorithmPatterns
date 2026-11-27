public class CountCollisionsOnARoad {
    /**
     * @param directions car directions (R, L, S)
     * @return           number of colliding cars
     */
    public int countCollisions(String directions) {
        int n = directions.length();

        int left = 0;

        while (left < n && directions.charAt(left) == 'L') left++;

        int right = n - 1;

        while (right >= 0 && directions.charAt(right) == 'R') right--;

        if (left > right) return 0;

        int collisions = 0;

        for (int i = left; i <= right; i++) {
            if (directions.charAt(i) != 'S') collisions++;
        }

        return collisions;
    }
}
