import java.util.*;

public class CourseScheduleII {
    /**
     * @param numCourses    total number of courses
     * @param prerequisites pairs [course, preReq]: preReq must come before course
     * @return              any valid course order, or an empty array if a cycle exists
     */
    public int[] findOrder(int numCourses, int[][] prerequisites) {
        List<List<Integer>> graph = new ArrayList<>();

        for (int i = 0; i < numCourses; i++) graph.add(new ArrayList<>());
        int[] inDegree = new int[numCourses];

        for (int[] pre : prerequisites) {
            graph.get(pre[1]).add(pre[0]);
            inDegree[pre[0]]++;
        }

        Queue<Integer> queue = new LinkedList<>();

        for (int i = 0; i < numCourses; i++) {
            if (inDegree[i] == 0) queue.offer(i);
        }

        int[] result = new int[numCourses];
        int written = 0;

        while (!queue.isEmpty()) {
            int course = queue.poll();
            result[written++] = course;

            for (int next : graph.get(course)) {
                if (--inDegree[next] == 0) queue.offer(next);
            }
        }

        return written == numCourses ? result : new int[0];
    }
}
