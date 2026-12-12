def read_graph(filename):
    # Створюємо список суміжності неорієнтованого графа.
    # Кожне ребро додаємо в обох напрямках.
    # Час: O(V + E), пам'ять: O(V + E).

    graph = {}

    with open(filename, "r") as file:
        for line in file:
            if not line.strip():
                continue

            source, targets = line.strip().split("-")
            source = int(source)

            for target in targets.split(","):
                target = int(target)

                graph.setdefault(source, set()).add(target)
                graph.setdefault(target, set()).add(source)

    return graph


def bfs(graph, sources):
    # Алгоритм: пошук у ширину (BFS).
    # Знаходимо найкоротші відстані від заданих вершин.
    # Кожну вершину та ребро обробляємо один раз.
    # Час: O(V + E), пам'ять: O(V).

    queue = list(sources)
    distances = {vertex: 0 for vertex in queue}

    for vertex in queue:
        for neighbor in graph[vertex]:
            if neighbor not in distances:
                distances[neighbor] = distances[vertex] + 1
                queue.append(neighbor)

    return distances


def part_one(graph):
    # Алгоритм: багатоджерельний BFS (Multi-source BFS).
    # Починаємо пошук одночасно з усіх граничних вершин.
    # Центр має найбільшу відстань до найближчої межі.
    # Відновлювати координати всієї сітки не потрібно.
    # Час: O(V + E), пам'ять: O(V).

    boundary = [
        vertex for vertex in graph
        if len(graph[vertex]) < 4
    ]

    distances = bfs(graph, boundary)

    return max(distances, key=distances.get)


def relative_position(vertex, dist_a, dist_b, side):
    # Манхеттенська геометрія (Manhattan Geometry).
    # Для двох сусідніх кутів:
    # dA = x + y, dB = side - x + y.
    # Розв'язуємо систему без перебору координат.
    # Час: O(1), пам'ять: O(1).

    x = (dist_a[vertex] - dist_b[vertex] + side) // 2
    y = dist_a[vertex] - x

    return x, y


def transform(point, swap, sx, sy):
    # Поворот або віддзеркалення координат.
    # Час: O(1), пам'ять: O(1).

    x, y = point

    if swap:
        x, y = y, x

    return sx * x, sy * y


def orient_grid(positions, anchors, target):
    # Перевіряємо 8 можливих орієнтацій квадрата:
    # 4 повороти та 4 віддзеркалення.
    # Перенесення визначаємо за першою опорною точкою.
    # Інші точки підтверджують правильну орієнтацію.
    # Час: O(1), пам'ять: O(1) для трьох опорних точок.

    for swap in (False, True):
        for sx in (1, -1):
            for sy in (1, -1):

                x, y = transform(positions[1], swap, sx, sy)

                tx = anchors[1][0] - x
                ty = anchors[1][1] - y

                valid = True

                for vertex, expected in anchors.items():
                    x, y = transform(
                        positions[vertex], swap, sx, sy
                    )

                    if (x + tx, y + ty) != expected:
                        valid = False
                        break

                if valid:
                    x, y = transform(
                        positions[target], swap, sx, sy
                    )

                    return x + tx, y + ty

    raise ValueError("Не вдалося визначити орієнтацію")


def part_two(graph):
    # Алгоритм: BFS та манхеттенська геометрія.
    # Виконуємо два BFS від сусідніх кутів сітки.
    # Обчислюємо координати лише потрібних вершин.
    # Визначаємо орієнтацію за трьома опорними точками.
    # Не відновлюємо та не повертаємо всю сітку.
    # Час: O(V + E), пам'ять: O(V).

    anchors = {
        1: (47, 30),
        2: (29, 59),
        3: (56, 35)
    }

    target = 2026

    corners = [
        vertex for vertex in graph
        if len(graph[vertex]) == 2
    ]

    corner_a = corners[0]
    dist_a = bfs(graph, [corner_a])

    # Найближчий інший кут є сусіднім.
    corner_b = min(
        corners[1:],
        key=dist_a.get
    )

    side = dist_a[corner_b]
    dist_b = bfs(graph, [corner_b])

    positions = {}

    for vertex in (*anchors, target):
        positions[vertex] = relative_position(
            vertex, dist_a, dist_b, side
        )

    return orient_grid(positions, anchors, target)


def main():
    graph = read_graph("2026/day6/input.txt")

    print("Part 1:", part_one(graph))

    x, y = part_two(graph)
    print("Part 2:", f"{x},{y}")


if __name__ == "__main__":
    main()