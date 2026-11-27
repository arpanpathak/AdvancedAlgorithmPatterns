#include <vector>

class MyCircularQueue {
    std::vector<int> queue;
    int front = 0, rear = 0, size = 0;

public:
    MyCircularQueue(int k) : queue(k) {}

    /**
     * @param value value to enqueue
     * @return      false if full
     */
    bool enQueue(int value) {
        if (isFull()) return false;
        queue[rear] = value;
        rear = (rear + 1) % queue.size();
        size++;
        return true;
    }

    /**
     * @return false if empty
     */
    bool deQueue() {
        if (isEmpty()) return false;
        front = (front + 1) % queue.size();
        size--;
        return true;
    }

    int Front() { return queue[front]; }

    int Rear() { return queue[(rear - 1 + queue.size()) % queue.size()]; }

    bool isEmpty() { return size == 0; }

    bool isFull() { return size == (int)queue.size(); }
};
