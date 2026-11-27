public class SeparateSquaresI {
    public double separateSquares(int[][] squares) {
        double low = Double.POSITIVE_INFINITY;
        double high = Double.NEGATIVE_INFINITY;
        double totalArea = 0.0;

        for (int[] sq : squares) {
            double y = sq[1];
            double side = sq[2];
            low = Math.min(low, y);
            high = Math.max(high, y + side);
            totalArea += side * side;
        }

        double halfArea = totalArea / 2.0;

        for (int iter = 0; iter < 60 && high - low > 1e-6; iter++) {
            double mid = low + (high - low) / 2.0;
            if (areaBelow(squares, mid) < halfArea) {
                low = mid;
            } else {
                high = mid;
            }
        }

        return high;
    }

    private double areaBelow(int[][] squares, double yLine) {
        double area = 0.0;

        for (int[] sq : squares) {
            double y = sq[1];
            double side = sq[2];
            if (y + side <= yLine) {
                area += side * side;
            } else if (y < yLine) {
                area += side * (yLine - y);
            }
        }

        return area;
    }
}
