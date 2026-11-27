import java.util.*;

public class SingleThreadedCPU {
    private record Task(int enqueueTime, int processingTime, int index) {}

    /**
     * @param tasks tasks[i] = [enqueueTime, processingTime]
     * @return      order of task indices executed
     */
    public int[] getOrder(int[][] tasks) {
        int n = tasks.length;
        Task[] all = new Task[n];

        for (int i = 0; i < n; i++) all[i] = new Task(tasks[i][0], tasks[i][1], i);
        Arrays.sort(all, Comparator.comparingInt(Task::enqueueTime));   // gate: by arrival

        PriorityQueue<Task> pq = new PriorityQueue<>(
            Comparator.comparingInt(Task::processingTime).thenComparingInt(Task::index));

        int[] result = new int[n];
        int written = 0;
        long time = 0;
        int i = 0;

        while (i < n || !pq.isEmpty()) {
            while (i < n && all[i].enqueueTime() <= time) {    // sweep arrivals
                pq.offer(all[i++]);
            }

            if (!pq.isEmpty()) {
                Task t = pq.poll();                            // shortest waiting task
                time += t.processingTime();
                result[written++] = t.index();
            } else {
                time = all[i].enqueueTime();                   // idle: jump to next arrival
            }
        }

        return result;
    }
}
