from collections import deque

def find_order(num_courses: int, prerequisites: list[list[int]]) -> list[int]:
    """
    @param num_courses:    total number of courses
    @param prerequisites:  pairs [course, pre_req]: pre_req must come before course
    @return:               any valid course order, or an empty array if a cycle exists
    """
    graph = [[] for _ in range(num_courses)]
    in_degree = [0] * num_courses

    for course, pre_req in prerequisites:
        graph[pre_req].append(course)
        in_degree[course] += 1

    queue = deque(i for i in range(num_courses) if in_degree[i] == 0)
    result = []

    while queue:
        course = queue.popleft()
        result.append(course)

        for next_course in graph[course]:
            in_degree[next_course] -= 1
            if in_degree[next_course] == 0:
                queue.append(next_course)

    return result if len(result) == num_courses else []
