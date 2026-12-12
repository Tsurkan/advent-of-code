DIRECTIONS = (
    (-1, 0), (0, 1),
    (1, 0), (0, -1)
)

TOP, RIGHT, BOTTOM, LEFT = range(4)


def read_rooms(filename):
    # Зчитуємо два квадратні шаблони кожного типу кімнати.
    # recursive — шаблони рекурсивного розгортання.
    # mundane — звичайні карти стін та проходів.
    #
    # L — розмір вхідного тексту.
    # Час: O(L), пам'ять: O(L).

    with open(filename, encoding='utf-8') as file:
        lines = [
            line.strip()
            for line in file
            if line.strip()
        ]

    recursive = {}
    mundane = {}

    i = 0

    while i < len(lines):

        name = lines[i].split('"')[1]
        i += 1

        size = len(lines[i])
        recursive[name] = lines[i:i + size]
        i += size

        size = len(lines[i])
        mundane[name] = lines[i:i + size]
        i += size

    return recursive, mundane


def add_edge(graph, a, b, weight):
    # Неорієнтований зважений граф.
    # Серед паралельних ребер залишаємо найкоротше, оскільки довші ребра не можуть покращити шлях.
    # Очікуваний час: O(1).

    if a != b and (
        b not in graph[a]
        or weight < graph[a][b]
    ):
        graph[a][b] = weight
        graph[b][a] = weight


def compress_graph(graph, ports):
    # Алгоритм: Graph Reduction (стиснення графа).
    # ports[(side, offset)] — вершина на межі кімнати.
    # Зберігаємо точні найкоротші відстані між граничними проходами, необхідними для з'єднання кімнат.
    # Використовуємо три правила:
    # 1. Видаляємо компоненти, які не з'єднують щонайменше два граничні проходи.
    # 2. Видаляємо внутрішні тупики: вершини зі ступенем 0 або 1.
    # 3. Стискаємо внутрішні вершини ступеня 2:
    #    a -- d1 -- v -- d2 -- b
    #    перетворюється на:
    #    a -- (d1 + d2) -- b
    # Граничні вершини не стискаємо, оскільки вони потрібні для з'єднання сусідніх кімнат.
    # V — кількість вершин графа.
    # E — кількість ребер графа.
    #
    # Очікуваний час: O(V + E).
    # Пам'ять: O(V + E).

    port_count = {}

    for v in ports.values():
        port_count[v] = port_count.get(v, 0) + 1

    visited = set()
    keep = set()

    # BFS: пошук компонент зв'язності.
    # Починаємо лише з граничних вершин.
    # Компоненти без граничних проходів взагалі не потрібно обходити.

    for start in port_count:

        if start in visited:
            continue

        queue = [start]
        visited.add(start)

        count = 0

        for v in queue:

            count += port_count.get(v, 0)

            for w in graph[v]:

                if w not in visited:
                    visited.add(w)
                    queue.append(w)

        if count >= 2:
            keep.update(queue)

    ports = {
        p: v
        for p, v in ports.items()
        if v in keep
    }

    boundary = set(ports.values())

    # Створюємо чергу внутрішніх вершин, які можна видалити або стиснути.
    # Не виконуємо повторний повний обхід графа після кожної зміни.

    queue = [
        v for v in keep
        if v not in boundary
        and len(graph[v]) <= 2
    ]

    for v in queue:

        if (
            v not in keep
            or v in boundary
            or len(graph[v]) > 2
        ):
            continue

        links = list(graph[v].items())

        keep.remove(v)

        for w, _ in links:
            del graph[w][v]

        # Вершину ступеня 2 замінюємо одним ребром із сумарною вагою.

        if len(links) == 2:

            (a, d1), (b, d2) = links

            add_edge(graph, a, b, d1 + d2)

        # Після видалення вершини її сусіди також можуть стати доступними для подальшого стискання.

        for w, _ in links:

            if (
                w not in boundary
                and len(graph[w]) <= 2
            ):
                queue.append(w)

    # Перенумеровуємо лише вершини, які залишилися після стискання.

    ids = {
        v: i
        for i, v in enumerate(keep)
    }

    reduced = [{} for _ in ids]

    for v, i in ids.items():

        reduced[i] = {
            ids[w]: d
            for w, d in graph[v].items()
        }

    return {
        p: ids[v]
        for p, v in ports.items()
    }, reduced


def build_mundane(grid):
    # Перетворюємо звичайну кімнату на граф, у якому вершини — доступні клітинки, а ребра — можливі переміщення.
    # Кожне переміщення має вартість 1.
    # Граничні проходи зберігаємо разом із координатами вздовж відповідної стіни.
    # Після побудови одразу стискаємо граф, щоб не зберігати зайві внутрішні клітинки.
    #
    # m — сторона звичайної кімнати.
    # Час: O(m^2).
    # Пам'ять: O(m^2).

    size = len(grid)

    cells = [
        (y, x)
        for y in range(size)
        for x in range(size)
        if grid[y][x] == '.'
    ]

    ids = {
        cell: i
        for i, cell in enumerate(cells)
    }

    graph = [{} for _ in cells]
    ports = {}

    for (y, x), v in ids.items():

        for dy, dx in DIRECTIONS:

            w = ids.get((y + dy, x + dx))

            if w is not None:
                add_edge(graph, v, w, 1)

        # Зберігаємо координати проходів на кожній із чотирьох сторін.

        if y == 0:
            ports[TOP, x] = v

        if x == size - 1:
            ports[RIGHT, y] = v

        if y == size - 1:
            ports[BOTTOM, x] = v

        if x == 0:
            ports[LEFT, y] = v

    return compress_graph(graph, ports)


def combine_rooms(template, summaries, child_size):
    # Алгоритм: Hierarchical Graph Composition (ієрархічне об'єднання графів).
    # Замість повного розгортання кімнати копіюємо лише стиснені графи дочірніх кімнат попереднього рівня.
    # З'єднуємо проходи сусідніх кімнат, якщо їхні координати збігаються.
    # Перетин межі між кімнатами коштує 1 крок.
    # Проходи зовнішньої межі отримують нові координати відповідно до розміру кімнат.
    # Після об'єднання знову стискаємо граф.
    # b — сторона рекурсивного шаблону.
    # Q — максимальний розмір дочірнього графа, включно з вершинами, ребрами та проходами.
    # Час: O(b^2 * Q).
    # Пам'ять: O(b^2 * Q).

    size = len(template)

    graph = []
    ports = {}
    blocks = {}

    for y, row in enumerate(template):

        for x, name in enumerate(row):

            child_ports, child_graph = summaries[name]

            shift = len(graph)

            # Копіюємо компактний граф кімнати, зміщуючи індекси її вершин.

            for links in child_graph:

                graph.append({
                    w + shift: d
                    for w, d in links.items()
                })

            current = {
                p: v + shift
                for p, v in child_ports.items()
            }

            blocks[y, x] = current

            for (side, offset), v in current.items():

                # Верхня межа або з'єднання з кімнатою, розташованою вище.

                if side == TOP:

                    if y == 0:

                        ports[
                            TOP,
                            x * child_size + offset
                        ] = v

                    else:

                        w = blocks[y - 1, x].get(
                            (BOTTOM, offset)
                        )

                        if w is not None:
                            add_edge(graph, v, w, 1)

                # Ліва межа або з'єднання з кімнатою, розташованою ліворуч.

                elif side == LEFT:

                    if x == 0:

                        ports[
                            LEFT,
                            y * child_size + offset
                        ] = v

                    else:

                        w = blocks[y, x - 1].get(
                            (RIGHT, offset)
                        )

                        if w is not None:
                            add_edge(graph, v, w, 1)

                # Зберігаємо зовнішні проходи правої та нижньої межі.
                # Внутрішні з'єднання будуть створені під час обробки наступних кімнат.

                elif side == RIGHT and x == size - 1:

                    ports[
                        RIGHT,
                        y * child_size + offset
                    ] = v

                elif side == BOTTOM and y == size - 1:

                    ports[
                        BOTTOM,
                        x * child_size + offset
                    ] = v

    return compress_graph(graph, ports)


def heap_push(heap, item):
    # Структура даних: Binary Min-Heap.
    # Власна реалізація мінімальної двійкової купи дозволяє використовувати алгоритм Дейкстри без бібліотеки heapq.
    # Після додавання переміщуємо елемент угору, доки не відновиться властивість мін-купи.
    # H — кількість елементів у купі.
    # Час: O(log H).

    i = len(heap)

    heap.append(item)

    while i:

        parent = (i - 1) // 2

        if heap[parent] <= item:
            break

        heap[i] = heap[parent]
        i = parent

    heap[i] = item


def heap_pop(heap):
    # Видаляємо та повертаємо мінімальний елемент.
    # Останній елемент переміщуємо на початок та опускаємо вниз, відновлюючи мін-купу.
    # Час: O(log H).

    result = heap[0]
    last = heap.pop()

    if heap:

        i = 0

        while 2 * i + 1 < len(heap):

            child = 2 * i + 1

            if (
                child + 1 < len(heap)
                and heap[child + 1] < heap[child]
            ):
                child += 1

            if last <= heap[child]:
                break

            heap[i] = heap[child]
            i = child

        heap[i] = last

    return result


def shortest_path(summary):
    # Алгоритм: Multi-Source Dijkstra.
    # Пошук найкоротшого шляху одночасно від усіх доступних проходів лівої межі.
    # Чому не використовуємо BFS:
    # Після стискання графа ребра мають різні ваги.
    # Одне ребро може представляти мільйони переміщень початковою картою.
    # BFS мінімізує кількість ребер, але не гарантує мінімальну сумарну вагу.
    # Алгоритм Дейкстри гарантує найкоротший шлях у графі з невід'ємними вагами.
    # Усі початкові вершини мають відстань 0.
    # Перша остаточно опрацьована вершина правої межі дає оптимальний результат.
    #
    # V — кількість вершин кінцевого графа.
    # E — кількість його ребер.
    #
    # Час: O((V + E) * log(V + E + 1)).
    # Пам'ять: O(V + E).

    ports, graph = summary

    starts = {
        v for (side, _), v in ports.items()
        if side == LEFT
    }

    goals = {
        v for (side, _), v in ports.items()
        if side == RIGHT
    }

    distances = {
        v: 0
        for v in starts
    }

    heap = []

    for v in starts:
        heap_push(heap, (0, v))

    while heap:

        distance, v = heap_pop(heap)

        # Пропускаємо застарілі записи, якщо знайдено коротший шлях.

        if distances[v] != distance:
            continue

        if v in goals:
            return distance

        for w, weight in graph[v].items():

            candidate = distance + weight

            if (
                w not in distances
                or candidate < distances[w]
            ):
                distances[w] = candidate

                heap_push(heap, (candidate, w))

    raise ValueError('Шлях не існує')


def part_one(recursive, mundane, expansions=8):
    # Основний алгоритм:
    # Bottom-Up Dynamic Programming
    # + Hierarchical Graph Composition
    # + Graph Reduction
    # + Multi-Source Dijkstra.
    #
    # Чому обрали саме цей підхід:
    # Повна карта зростає експоненційно з кожним рекурсивним розгортанням.
    # Звичайний BFS, Dijkstra або A* на повній карті потребували б надзвичайно багато часу та пам'яті.
    # Однакові типи кімнат на одному рівні мають однакову внутрішню структуру.
    # Тому застосовуємо Dynamic Programming: обчислюємо стиснений граф кожного типу кімнати лише один раз на кожному рівні.
    # Ключ стану DP: (тип кімнати, рівень розгортання).
    # Використовуємо підхід Bottom-Up: від звичайних кімнат до найбільшої кімнати T.
    # Не використовуємо рекурсію, оскільки рівні можна обчислювати послідовно.
    # Зберігаємо лише сусідні рівні DP (Rolling DP), а не всю історію графів.
    #
    # R — кількість типів кімнат.
    # b — сторона рекурсивного шаблону.
    # m — сторона звичайної кімнати.
    # D — кількість композицій.
    # Q_l — максимальний розмір стисненого графа кімнати на рівні l.
    #
    # Час побудови базових графів: O(R * m^2).
    # Час рекурсивних композицій: O(R * b^2 * sum(Q_l)), l = 0..D-1.
    # Пам'ять: O(R * b^2 * max(Q_l)).
    # Додатково виконуємо алгоритм Дейкстри для кінцевого стисненого графа.
    # Розмір Q_l залежить від структури кімнат.
    # У найгіршому випадку він може зростати експоненційно з глибиною.
    # Проте для карт із малою кількістю значущих проходів та розгалужень стиснені графи залишаються компактними навіть після багатьох розгортань.

    b = len(recursive['T'])
    m = len(mundane['T'])

    # Перевіряємо сумісність розмірів шаблонів.

    if any(
        len(g) != b
        or any(len(row) != b for row in g)
        for g in recursive.values()
    ):
        raise ValueError(
            'Різні розміри рекурсивних шаблонів'
        )

    if any(
        len(g) != m
        or any(len(row) != m for row in g)
        for g in mundane.values()
    ):
        raise ValueError(
            'Різні розміри звичайних кімнат'
        )

    # Базовий рівень DP.

    summaries = {
        name: build_mundane(grid)
        for name, grid in mundane.items()
    }

    child_size = m

    # Послідовно будуємо наступні рівні.
    # Кожен тип кімнати обчислюємо один раз.

    for _ in range(expansions):

        summaries = {
            name: combine_rooms(
                template,
                summaries,
                child_size
            )
            for name, template in recursive.items()
        }

        child_size *= b

    # Важливий нюанс:
    # Початковий рекурсивний шаблон T вже є одним додатковим рівнем композиції.
    # Тому для восьми рекурсивних розгортань потрібно загалом дев'ять композицій.
    # На останньому рівні обчислюємо лише T, оскільки інші типи кімнат більше не потрібні.

    workshop = combine_rooms(
        recursive['T'],
        summaries,
        child_size
    )

    return shortest_path(workshop)


def part_two():
    # Умову другої частини немає.
    return None


def main():
    recursive, mundane = read_rooms('2026/day12/input.txt')

    print('Part 1:', part_one(recursive, mundane))
    print('Part 2:', part_two())


if __name__ == '__main__':
    main()