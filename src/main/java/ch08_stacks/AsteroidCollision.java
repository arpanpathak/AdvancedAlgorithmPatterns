import java.util.*;

public class AsteroidCollision {
    /**
     * @param asteroids signed asteroid sizes
     * @return          survivors after all collisions
     */
    public int[] asteroidCollision(int[] asteroids) {
        Deque<Integer> stack = new ArrayDeque<>();

        for (int a : asteroids) {
            if (a > 0) { stack.push(a); continue; }

            while (!stack.isEmpty() && stack.peek() > 0 && stack.peek() < -a) {
                stack.pop();                            // the + loses
            }

            if (stack.isEmpty() || stack.peek() < 0) stack.push(a);
            else if (stack.peek() == -a) stack.pop();   // both die
        }

        int[] result = new int[stack.size()];

        for (int i = result.length - 1; i >= 0; i--) result[i] = stack.pop();
        return result;
    }
}
