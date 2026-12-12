DIRECTIONS = (
    (-1, 0), (1, 0),
    (0, -1), (0, 1)
)


def read_regions(filename):
    # Зчитуємо регіони, розділені порожніми рядками.
    # N — загальна кількість клітинок усіх регіонів.
    # Час: O(N), пам'ять: O(N).

    regions = []
    region = []

    with open(filename, encoding='utf-8') as file:
        for line in file:
            line = line.strip()

            if line:
                region.append(line)
            elif region:
                regions.append(region)
                region = []

    if region:
        regions.append(region)

    return regions


def prepare_region(region):
    # Алгоритм: BFS (Breadth-First Search) та компоненти зв'язності.
    # Кожен робот має незалежну область з одним укриттям.
    # Присвоюємо доступним клітинкам індекси та заздалегідь будуємо переходи для чотирьох команд (Precomputation).
    # Це усуває повторні перевірки стін, координат та меж карти під час пошуку A*.
    #
    # N — кількість клітинок регіону.
    # Час: O(N), пам'ять: O(N).

    height, width = len(region), len(region[0])

    if any(len(row) != width for row in region):
        raise ValueError('Непрямокутний регіон')

    visited = set()
    robots = []

    for y, row in enumerate(region):
        for x, tile in enumerate(row):

            if tile != '@':
                continue

            if (y, x) in visited:
                raise ValueError('Спільна область роботів')

            cells = [(y, x)]
            ids = {(y, x): 0}

            moves = []
            shelters = []

            # BFS: визначаємо доступну область робота.
            # Використовуємо список як чергу.
            # Додавання в кінець — O(1) амортизовано.
            # Не використовуємо pop(0), оскільки видалення першого елемента коштує O(N).

            for cy, cx in cells:

                current = ids[cy, cx]

                if region[cy][cx] == 'S':
                    shelters.append(current)

                if region[cy][cx] == '@' and current != 0:
                    raise ValueError('Спільна область роботів')

                transitions = []

                for dy, dx in DIRECTIONS:
                    ny, nx = cy + dy, cx + dx

                    if (
                        0 <= ny < height
                        and 0 <= nx < width
                        and region[ny][nx] != '#'
                    ):
                        position = (ny, nx)

                        if position not in ids:
                            ids[position] = len(cells)
                            cells.append(position)

                        transitions.append(ids[position])

                    else:
                        # Якщо рух неможливий через стіну, робот залишається на місці.
                        transitions.append(current)

                moves.append(tuple(transitions))

            visited.update(ids)

            if len(shelters) != 1:
                raise ValueError(
                    'Потрібне одне укриття на робота'
                )

            goal = shelters[0]

            # BFS від укриття до всіх доступних клітинок.
            # Усі переміщення мають однакову вартість, а сусідні вільні клітинки з'єднані в обидва боки.
            # Тому BFS гарантує точні найкоротші відстані до укриття з кожної клітинки.
            #
            # V — кількість доступних клітинок робота.
            # Час: O(V), пам'ять: O(V).

            distances = [-1] * len(cells)
            distances[goal] = 0

            queue = [goal]

            for current in queue:
                for neighbor in moves[current]:

                    if distances[neighbor] == -1:
                        distances[neighbor] = (
                            distances[current] + 1
                        )
                        queue.append(neighbor)

            robots.append((moves, distances, goal))

    return robots


def part_one(regions):
    # Алгоритм: BFS (Breadth-First Search).
    # Пошук у ширину гарантує найкоротший шлях у невиваженому графі.
    # DFS не гарантує найкоротшого шляху, а алгоритм Дейкстри є надлишковим.
    # Незалежні області виключають зіткнення роботів.
    # Тому достатньо підсумувати найкоротші відстані кожного робота до відповідного укриття.
    # Відстані вже обчислено під час підготовки.
    #
    # R — загальна кількість роботів.
    # Час цієї функції: O(R).
    # Додаткова пам'ять: O(1).

    result = 1

    for robots in regions:
        result *= sum(
            distances[0]
            for _, distances, _ in robots
        )

    return result


def heuristic(state, distances):
    # Евристична функція алгоритму A*.
    #
    # h(s) = max(d1, d2, ..., dK)
    #
    # Використовуємо найбільшу відстань серед усіх роботів до відповідних укриттів.
    # Не використовуємо суму відстаней, оскільки одна команда може одночасно переміщувати декількох роботів.
    # Максимальна відстань ніколи не завищує справжню кількість необхідних команд.
    # За одну команду відстань кожного робота може зменшитися не більше ніж на 1.
    # Тому евристика є допустимою та узгодженою (Admissible and Consistent Heuristic).
    # Це гарантує оптимальність результату A*.
    #
    # K — кількість роботів.
    # Час: O(K), додаткова пам'ять: O(1).

    return max(
        table[position]
        for table, position in zip(distances, state)
    )


def solve_broadcast(robots):
    # Алгоритм: A* (A-Star Search).
    # Використовуємо пошук у просторі спільних станів (State Space Search).
    # Стан — кортеж індексів поточних позицій усіх роботів.
    # Кожна команда створює новий спільний стан.
    # A* використовує функцію пріоритету: f = g + h
    #
    # g — кількість уже виконаних команд.
    # h — нижня оцінка кількості решти команд.
    #
    # Чому обрали A* замість звичайного BFS:
    # BFS досліджує стани за відстанню від початку, не враховуючи відстань до кінцевої цілі.
    # A* використовує евристику та спрямовує пошук до перспективніших станів, завдяки чому може значно скоротити простір пошуку.
    #
    # K — кількість роботів.
    # Vi — кількість доступних клітинок i-го робота.
    # S = V1 * V2 * ... * VK — верхня межа кількості можливих спільних станів.
    #
    # Кожен стан має максимум чотири переходи.
    # Створення кортежу, його хешування та обчислення евристики потребують O(K) часу.
    # Узгоджена евристика дозволяє розкрити кожен стан не більше одного разу.
    #
    # Очікуваний час у найгіршому випадку: O(K * S).
    # Просторова складність: O(K * S).
    #
    # Кількість спільних станів може експоненційно зростати зі збільшенням кількості роботів.

    start = (0,) * len(robots)
    goal = tuple(robot[2] for robot in robots)

    if start == goal:
        return 0

    moves = [robot[0] for robot in robots]
    distances = [robot[1] for robot in robots]

    priority = heuristic(start, distances)

    # Bucket Priority Queue — групи пріоритетів.
    # Пріоритети A* є цілими числами.
    # Кожна група містить стани з однаковим f.
    # Узгодженість евристики гарантує, що f уздовж шляху не зменшується.
    # Тому переглядаємо групи лише в порядку зростання пріоритету.
    # Додавання та вилучення зі списку: O(1) амортизовано.
    # Усередині одного пріоритету використовуємо порядок LIFO, який не впливає на оптимальність.
    # Це дозволяє обійтися без heapq, сортування.

    buckets = [
        [] for _ in range(priority + 1)
    ]

    buckets[priority].append((0, start))

    # Словник найкращих відомих відстаней.
    # Ключ — кортеж позицій усіх роботів.
    # Значення — мінімальна відома кількість команд.
    #
    # Це запобігає повторному дослідженню станів через довші або рівноцінні шляхи.

    best = {start: 0}

    while priority < len(buckets):

        if not buckets[priority]:
            priority += 1
            continue

        distance, state = buckets[priority].pop()

        # Пропускаємо застарілі записи, якщо пізніше знайдено коротший шлях до того самого стану.

        if best[state] != distance:
            continue

        # A* гарантує мінімальну кількість команд, коли цільовий стан вилучено з черги з найменшим пріоритетом.

        if state == goal:
            return distance

        new_distance = distance + 1

        for direction in range(4):

            # Усі роботи одночасно отримують одну й ту саму команду.
            # Роботи, які вже перебувають в укритті, також виконують команду та можуть залишити укриття.
            # Використовуємо готові переходи, тому не перевіряємо стіни та координати.
            # Створення нового стану: O(K).

            next_state = tuple(
                transitions[position][direction]
                for transitions, position in zip(moves, state)
            )

            # Відкидаємо гірші та рівноцінні шляхи.
            # Команди, які не змінили жодної позиції, також автоматично відкидаються.

            previous = best.get(next_state)

            if (
                previous is not None
                and previous <= new_distance
            ):
                continue

            best[next_state] = new_distance

            new_priority = (
                new_distance
                + heuristic(next_state, distances)
            )

            # Створюємо нові групи пріоритетів лише за потреби.

            if new_priority >= len(buckets):
                buckets.extend(
                    [] for _ in range(
                        new_priority - len(buckets) + 1
                    )
                )

            buckets[new_priority].append(
                (new_distance, next_state)
            )

    raise ValueError('Розв’язок не знайдено')


def part_two(regions):
    # Незалежно розв'язуємо кожен регіон.
    # Мінімальну кількість спільних команд знаходимо за допомогою алгоритму A*.
    # Результати перемножуємо згідно з умовою.
    # Загальний час — сума часу пошуку в усіх регіонах.
    # Пікова додаткова пам'ять визначається найскладнішим регіоном, оскільки пошук виконується послідовно.

    result = 1

    for robots in regions:
        result *= solve_broadcast(robots)

    return result


def main():
    # Part 1: BFS.
    # Part 2: A* + Bucket Priority Queue.
    #
    # Умова застосування: кожен робот перебуває в незалежній області з одним укриттям.

    regions = [
        prepare_region(region)
        for region in read_regions('2026/day10/input.txt')
    ]

    print('Part 1:', part_one(regions))
    print('Part 2:', part_two(regions))


if __name__ == '__main__':
    main()