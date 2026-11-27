#include <queue>

class MovingAverage {
    std::queue<int> window;
    int size;
    double sum = 0;

public:
    MovingAverage(int size) : size(size) {}

    /**
     * @param val new value
     * @return    average of the last `size` values
     */
    double next(int val) {
        window.push(val);
        sum += val;

        if ((int)window.size() > size) {
            sum -= window.front();
            window.pop();
        }

        return sum / window.size();
    }
};
