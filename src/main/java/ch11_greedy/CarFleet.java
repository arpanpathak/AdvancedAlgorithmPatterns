import java.util.*;

public class CarFleet {
    /**
     * @param target   destination distance
     * @param position position[i] of car i
     * @param speed    speed[i] of car i
     * @return         number of fleets reaching the target
     */
    public int carFleet(int target, int[] position, int[] speed) {
        int n = position.length;
        double[][] cars = new double[n][2];       // {position, time to reach target}

        for (int i = 0; i < n; i++) {
            cars[i][0] = position[i];
            cars[i][1] = (double) (target - position[i]) / speed[i];
        }
        Arrays.sort(cars, (a, b) -> Double.compare(b[0], a[0]));   // position descending

        int fleets = 0;
        double slowest = 0;

        for (double[] car : cars) {
            if (car[1] > slowest) {               // later than the fleet ahead: new fleet
                fleets++;
                slowest = car[1];
            }
        }

        return fleets;
    }
}
