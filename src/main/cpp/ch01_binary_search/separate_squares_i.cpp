#include <algorithm>
#include <limits>
#include <vector>

class SeparateSquaresI {
public:
    double separateSquares(const std::vector<std::vector<int>>& squares) {
        double low = std::numeric_limits<double>::infinity();
        double high = -std::numeric_limits<double>::infinity();
        double totalArea = 0.0;

        for (const auto& sq : squares) {
            double y = static_cast<double>(sq[1]);
            double side = static_cast<double>(sq[2]);
            low = std::min(low, y);
            high = std::max(high, y + side);
            totalArea += side * side;
        }

        double halfArea = totalArea / 2.0;

        for (int iter = 0; iter < 60 && high - low > 1e-6; ++iter) {
            double mid = low + (high - low) / 2.0;
            if (areaBelow(squares, mid) < halfArea) {
                low = mid;
            } else {
                high = mid;
            }
        }

        return high;
    }

private:
    double areaBelow(const std::vector<std::vector<int>>& squares, double yLine) const {
        double area = 0.0;

        for (const auto& sq : squares) {
            double y = static_cast<double>(sq[1]);
            double side = static_cast<double>(sq[2]);
            if (y + side <= yLine) {
                area += side * side;
            } else if (y < yLine) {
                area += side * (yLine - y);
            }
        }

        return area;
    }
};
