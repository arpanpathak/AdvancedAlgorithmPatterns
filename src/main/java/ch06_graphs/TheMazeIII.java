import java.util.*;

public class TheMazeIII {
    private static class State {
        int dist, x, y;
        String path;

        State(int dist, int x, int y, String path) {
            this.dist = dist;
            this.x = x;
            this.y = y;
            this.path = path;
        }
    }

    /**
     * @param maze 0/1 maze
     * @param ball start cell
     * @param hole target cell
     * @return     shortest path directions, or "impossible"
     */
    public String findShortestWay(int[][] maze, int[] ball, int[] hole) {
        int m = maze.length, n = maze[0].length;
        String[][] dirs = {{"1", "0", "d"}, {"0", "-1", "l"}, {"0", "1", "r"}, {"-1", "0", "u"}};

        PriorityQueue<State> pq = new PriorityQueue<>((a, b) ->
            a.dist != b.dist ? a.dist - b.dist : a.path.compareTo(b.path));

        String[][] best = new String[m][n];

        for (String[] row : best) Arrays.fill(row, "");

        pq.offer(new State(0, ball[0], ball[1], ""));

        while (!pq.isEmpty()) {
            State state = pq.poll();

            if (state.x == hole[0] && state.y == hole[1]) return state.path;
            if (!best[state.x][state.y].isEmpty() &&
                state.path.compareTo(best[state.x][state.y]) >= 0 &&
                state.dist > 0) continue;

            best[state.x][state.y] = state.path;

            for (String[] d : dirs) {
                int dr = Integer.parseInt(d[0]), dc = Integer.parseInt(d[1]);
                int nx = state.x, ny = state.y, nd = state.dist;

                while (nx + dr >= 0 && nx + dr < m && ny + dc >= 0 && ny + dc < n
                        && maze[nx + dr][ny + dc] == 0) {
                    nx += dr;
                    ny += dc;
                    nd++;

                    if (nx == hole[0] && ny == hole[1]) break;
                }

                pq.offer(new State(nd, nx, ny, state.path + d[2]));
            }
        }

        return "impossible";
    }
}
