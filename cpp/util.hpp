// C++ version of the data structures in src/final_project/util.py
#pragma once

#include <cstdint>
#include <deque>
#include <queue>
#include <tuple>
#include <vector>

template <class T>
class Stack {  // last-in-first-out
public:
    void push(const T& item) { list.push_back(item); }
    T pop() { T item = list.back(); list.pop_back(); return item; }
    bool isEmpty() const { return list.empty(); }
private:
    std::vector<T> list;
};

template <class T>
class Queue {  // first-in-first-out
public:
    void push(const T& item) { list.push_back(item); }
    T pop() { T item = list.front(); list.pop_front(); return item; }
    bool isEmpty() const { return list.empty(); }
private:
    std::deque<T> list;
};

template <class T>
class PriorityQueue {  // lowest priority first; ties go to the earliest pushed, like heapq
public:
    void push(const T& item, double priority) {
        heap.push(Entry{priority, count, item});
        count += 1;
    }
    T pop() { T item = heap.top().item; heap.pop(); return item; }
    bool isEmpty() const { return heap.empty(); }
private:
    struct Entry {
        double priority;
        std::uint64_t count;
        T item;
    };
    struct Later {  // makes std::priority_queue a min-heap on (priority, count)
        bool operator()(const Entry& a, const Entry& b) const {
            return std::tie(a.priority, a.count) > std::tie(b.priority, b.count);
        }
    };
    std::priority_queue<Entry, std::vector<Entry>, Later> heap;
    std::uint64_t count = 0;
};
