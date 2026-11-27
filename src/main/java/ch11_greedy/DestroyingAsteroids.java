import java.util.*;

public class DestroyingAsteroids {
    /**
     * @param mass      starting mass
     * @param asteroids asteroid masses
     * @return          true iff all can be destroyed
     */
    public boolean asteroidsDestroyed(int mass, int[] asteroids) {
        long current = mass;
        Arrays.sort(asteroids);

        for (int a : asteroids) {
            if (a > current) return false;
            current += a;
        }

        return true;
    }
}
