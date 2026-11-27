#include <vector>

class FloodFill {
    void dfs(std::vector<std::vector<int>>& image, int r, int c, int start, int color) {
        if (r < 0 || r >= (int)image.size() || c < 0 || c >= (int)image[0].size()
            || image[r][c] != start) return;
        image[r][c] = color;                            // paint
        dfs(image, r + 1, c, start, color);             // down, up, right, left
        dfs(image, r - 1, c, start, color);
        dfs(image, r, c + 1, start, color);
        dfs(image, r, c - 1, start, color);
    }

public:
    /**
     * @param image pixel grid
     * @param sr    start row
     * @param sc    start column
     * @param color new color for the connected region
     * @return      the painted grid
     */
    std::vector<std::vector<int>> floodFill(std::vector<std::vector<int>>& image,
                                            int sr, int sc, int color) {
        int start = image[sr][sc];
        if (start != color) dfs(image, sr, sc, start, color);
        return image;
    }
};
