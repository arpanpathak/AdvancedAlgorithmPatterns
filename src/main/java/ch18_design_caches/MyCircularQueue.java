public class MyCircularQueue {
    private final int[] queue;
    private int front = 0, rear = 0, size = 0;

    public MyCircularQueue(int k) {
        queue = new int[k];
    }

    /**
     * @param value value to enqueue
     * @return      false if full
     */
    public boolean enQueue(int value) {
        if (isFull()) return false;
        queue[rear] = value;
        rear = (rear + 1) % queue.length;
        size++;
        return true;
    }

    /**
     * @return false if empty
     */
    public boolean deQueue() {
        if (isEmpty()) return false;
        front = (front + 1) % queue.length;
        size--;
        return true;
    }

    public int Front() { return queue[front]; }

    public int Rear() { return queue[(rear - 1 + queue.length) % queue.length]; }

    public boolean isEmpty() { return size == 0; }

    public boolean isFull() { return size == queue.length; }
}
