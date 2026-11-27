#include <string>

class RobotBoundedInCircle {
public:
    /**
     * @param instructions G/L/R commands
     * @return            true iff the path is bounded
     */
    bool isRobotBounded(std::string instructions) {
        int x = 0, y = 0, dir = 0;                       // 0=N 1=E 2=S 3=W
        int dirs[4][2] = {{0, 1}, {1, 0}, {0, -1}, {-1, 0}};

        for (char c : instructions) {
            if (c == 'G') { x += dirs[dir][0]; y += dirs[dir][1]; }
            else if (c == 'L') dir = (dir + 3) % 4;
            else dir = (dir + 1) % 4;
        }

        return (x == 0 && y == 0) || dir != 0;
    }
};
