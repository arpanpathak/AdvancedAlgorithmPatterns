import java.util.*;

public class MovingAverage {
    private final Deque<Integer> window = new LinkedList<>();
    private final int size;
    private double sum = 0;

    public MovingAverage(int size) { this.size = size; }

    /**
     * @param val new value
     * @return    average of the last `size` values
     */
    public double next(int val) {
        window.offer(val);
        sum += val;

        if (window.size() > size) sum -= window.poll();
        return sum / window.size();
    }
}
