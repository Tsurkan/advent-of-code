SHAPES = {
    '|': 5,
    '-': 10,
    'F': 6,
    '7': 12,
    'L': 3,
    'J': 9
}

COSTS = {
    5: 2,
    10: 3,
    6: 5,
    12: 7,
    3: 11,
    9: 13
}


def read_board(filename):
    # Зчитуємо плату.
    with open(filename, encoding='utf-8') as file:
        return [
            line.strip()
            for line in file
            if line.strip()
        ]


def prepare(board):
    # Алгоритм: представлення плати у вигляді графа (Edge-Based Representation).
    #
    # Вершини — доріжки, ребра — можливі з'єднання.
    # Кожне ребро має три можливі стани: -1 — невідоме, 0 — заборонене, 1 — обов'язкове.
    # Нумеруємо лише активні клітинки. Бітові маски визначають напрямки з'єднань.
    #
    # N — загальна кількість клітинок плати.
    # Час: O(N), пам'ять: O(N).

    h, w = len(board), len(board[0])

    ids = [-1] * (h * w)
    tiles, factors = [], []

    for y, row in enumerate(board):
        if len(row) != w:
            raise ValueError('Непрямокутна плата')

        for x, tile in enumerate(row):
            if tile == '#':
                continue

            ids[y * w + x] = len(tiles)
            tiles.append(tile)
            factors.append(1 + y + 1000 * x)

    adj = [[] for _ in tiles]
    edges, state = [], []

    for y in range(h):
        for x in range(w):
            a = ids[y * w + x]

            if a < 0:
                continue

            # Кожне ребро створюємо лише один раз.
            for dy, dx, da, db in (
                (0, 1, 2, 8),
                (1, 0, 4, 1)
            ):
                if y + dy >= h or x + dx >= w:
                    continue

                b = ids[(y + dy) * w + x + dx]

                if b < 0:
                    continue

                e = len(edges)

                edges.append((a, b))
                adj[a].append((e, b, da))
                adj[b].append((e, a, db))

                values = [
                    int(bool(SHAPES[tiles[v]] & d))
                    for v, d in ((a, da), (b, db))
                    if tiles[v] != '.'
                ]

                if (
                    len(values) == 2
                    and values[0] != values[1]
                ):
                    raise ValueError('Несумісні доріжки')

                state.append(values[0] if values else -1)

    for v, tile in enumerate(tiles):
        if (
            tile != '.'
            and SHAPES[tile] & ~sum(
                d for _, _, d in adj[v]
            )
        ):
            raise ValueError('Доріжка виходить за межі')

    return edges, adj, factors, state


def print_time(state, adj, factors):
    # Враховуємо лише вершини з двома підтвердженими ребрами.
    # Бітова маска визначає форму доріжки.
    # Час друку = базовий час * позиційний множник.
    # Час: O(N), додаткова пам'ять: O(1).

    total = 0

    for v, links in enumerate(adj):
        mask = sum(
            d for e, _, d in links
            if state[e] == 1
        )

        if mask in COSTS:
            total += COSTS[mask] * factors[v]

    return total


def part_one(edges, adj, state, factors):
    # Алгоритм: поширення обмежень (Constraint Propagation).
    # Кожна вершина повинна мати рівно два з'єднання.
    # Якщо два ребра вже ввімкнено, решта заборонені.
    # Якщо залишилося рівно два можливих ребра, вони стають обов'язковими.
    # Черга перевіряє лише змінені вершини.
    # Кожне ребро визначається не більше одного разу.
    # Не перебираємо можливі конфігурації плати.
    # Час: O(N), пам'ять: O(N).

    state = state.copy()
    queue = list(range(len(adj)))

    for v in queue:
        on = sum(
            state[e] == 1
            for e, _, _ in adj[v]
        )

        unknown = [
            e for e, _, _ in adj[v]
            if state[e] == -1
        ]

        if on > 2 or on + len(unknown) < 2:
            raise ValueError('Суперечність')

        if on == 2 or on + len(unknown) == 2:
            value = int(on != 2)

            for e in unknown:
                state[e] = value
                queue.extend(edges[e])

    return print_time(state, adj, factors), state


class Solver:

    def __init__(self, edges, adj, initial):
        self.edges = edges
        self.adj = adj
        self.n = len(adj)

        self.state = [-1] * len(edges)

        # Кількість обов'язкових та невідомих ребер.
        self.on = [0] * self.n
        self.free = [len(a) for a in adj]

        # Rollback DSU (Disjoint Set Union).
        # Зберігаємо компоненти зв'язності.
        # Об'єднання виконуємо за розміром, без стиснення шляхів для можливості відкату.
        # Кожна компонента обов'язкових ребер є шляхом або циклом.
        #
        # Пошук кореня: O(log N).
        # Пам'ять: O(N).

        self.parent = list(range(self.n))
        self.size = [1] * self.n
        self.ends = [(v, v) for v in range(self.n)]

        # Журнал змін для зворотного пошуку.
        self.trail = []

        # Bucket MRV: групи вершин за кількістю допустимих форм.
        self.buckets = [[] for _ in range(7)]
        self.slot = [-1] * self.n

        for v in range(self.n):
            self.add_bucket(v)

        self.initial = initial

    def bucket(self, v):
        # MRV (Minimum Remaining Values).
        #
        # Визначаємо кількість можливих пар ребер.
        # Максимум — 6 допустимих форм.
        # Найбільш обмежені вершини обробляємо першими.
        # Час: O(1).

        u = self.free[v]
        k = 2 - self.on[v]

        if 0 < k < u:
            return u if k == 1 or k == u - 1 else 6

        return 0

    def add_bucket(self, v):
        b = self.bucket(v)
        self.slot[v] = -1

        if b:
            self.slot[v] = len(self.buckets[b])
            self.buckets[b].append(v)

    def remove_bucket(self, v):
        # Видалення обміном з останнім елементом.
        # Не виконуємо лінійний пошук у списку.
        # Час: O(1).

        p = self.slot[v]

        if p >= 0:
            items = self.buckets[self.bucket(v)]
            last = items.pop()

            if p < len(items):
                items[p] = last
                self.slot[last] = p

            self.slot[v] = -1

    def root(self, v):
        # Пошук кореня компоненти DSU.
        # Об'єднання за розміром обмежує висоту дерева величиною O(log N).

        while self.parent[v] != v:
            v = self.parent[v]

        return v

    def assign(self, e, value, queue):
        # Визначаємо стан ребра та оновлюємо локальні обмеження і компоненти зв'язності.

        old = self.state[e]

        if old != -1:
            return old == value

        a, b = self.edges[e]

        self.trail.append((0, e, value))
        self.state[e] = value

        for v in (a, b):
            self.remove_bucket(v)

            self.free[v] -= 1
            self.on[v] += value

            self.add_bucket(v)

        queue.extend((a, b))

        if any(
            self.on[v] > 2
            or self.on[v] + self.free[v] < 2
            for v in (a, b)
        ):
            return False

        if not value:
            return True

        ra = self.root(a)
        rb = self.root(b)

        # Cycle Pruning: забороняємо передчасні цикли.
        # Якщо вершини вже в одній компоненті, нове ребро замикає контур.
        # Замикання дозволене лише тоді, коли компонента охоплює всі активні вершини.

        if ra == rb:
            return self.size[ra] == self.n

        # Union by Size: меншу компоненту приєднуємо до більшої.

        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra
            a, b = b, a

        ea = self.ends[ra]
        eb = self.ends[rb]

        left = ea[1] if ea[0] == a else ea[0]
        right = eb[1] if eb[0] == b else eb[0]

        self.trail.append((
            1, ra, rb, self.size[ra], ea
        ))

        self.parent[rb] = ra
        self.size[ra] += self.size[rb]
        self.ends[ra] = (left, right)

        # Якщо кінці неповного шляху сусідні, одразу забороняємо ребро, яке могло б замкнути передчасний цикл.
        # Це дозволяє поширювати додаткові обмеження без повного обходу графа.

        if self.size[ra] < self.n:
            for f, v, _ in self.adj[left]:
                if v == right and self.state[f] == -1:
                    if not self.assign(f, 0, queue):
                        return False

        return True

    def undo(self, mark):
        # Trail + Rollback DSU.
        #
        # Відновлюємо лише змінені ребра, компоненти та групи MRV, а не копіюємо всю плату.
        # Час пропорційний кількості скасованих змін.
        # Пам'ять журналу вздовж однієї гілки: O(N).

        while len(self.trail) > mark:
            item = self.trail.pop()

            if item[0] == 1:
                _, a, b, size, ends = item

                self.parent[b] = b
                self.size[a] = size
                self.ends[a] = ends

            else:
                _, e, value = item

                self.state[e] = -1

                for v in self.edges[e]:
                    self.remove_bucket(v)

                    self.free[v] += 1
                    self.on[v] -= value

                    self.add_bucket(v)

    def propagate(self, queue):
        # Constraint Propagation.
        # Кожна вершина повинна мати ступінь 2.
        # Обробляємо лише вершини, стан яких змінився.
        # Локальні обмеження визначають нові ребра, а DSU одночасно перевіряє утворення циклів.
        # Найгірший час одного поширення: O(N * log N) з урахуванням DSU.

        for v in queue:
            on = self.on[v]
            u = self.free[v]

            if on > 2 or on + u < 2:
                return False

            if u and (on == 2 or on + u == 2):
                value = int(on != 2)

                for e, _, _ in self.adj[v]:
                    if self.state[e] == -1:
                        if not self.assign(e, value, queue):
                            return False

        return True

    def graph_check(self, parity):
        # Алгоритм Тар'яна (Tarjan's Algorithm).
        # Використовуємо ітеративний DFS.
        # Connectivity Pruning: граф можливих з'єднань повинен бути зв'язним.
        # Bridge Detection: якщо граф містить міст або точку артикуляції, гамільтонів цикл побудувати неможливо.
        # Parity Pruning: замкнений контур перетинає межу будь-якої області парну кількість разів.
        # У графі невідомих ребер стан мосту можна визначити через XOR парностей ступенів вершин відповідного піддерева.
        #
        # Час: O(N), пам'ять: O(N), оскільки кожна вершина має максимум чотири сусіди.

        n = self.n

        tin = [-1] * n
        low = [0] * n

        parent = [-1] * n
        pe = [-1] * n

        cursor = [0] * n
        children = [0] * n

        need = (
            [v & 1 for v in self.on]
            if parity
            else [0] * n
        )

        forced = []
        time = 0

        for start in range(n):

            if tin[start] >= 0:
                continue

            # Перевірка зв'язності можливого графа.
            if not parity and time:
                return None

            tin[start] = low[start] = time
            time += 1

            stack = [start]

            while stack:
                v = stack[-1]

                if cursor[v] < len(self.adj[v]):
                    e, w, _ = self.adj[v][cursor[v]]

                    cursor[v] += 1
                    s = self.state[e]

                    if (
                        e == pe[v]
                        or (s != -1 if parity else s == 0)
                    ):
                        continue

                    if tin[w] < 0:
                        parent[w] = v
                        pe[w] = e

                        children[v] += 1

                        tin[w] = low[w] = time
                        time += 1

                        stack.append(w)

                    else:
                        low[v] = min(low[v], tin[w])

                else:
                    stack.pop()

                    p = parent[v]

                    if p < 0:
                        if parity and need[v]:
                            return None

                        if not parity and children[v] > 1:
                            return None

                        continue

                    # Виявлення мосту.
                    if low[v] > tin[p]:
                        if not parity:
                            return None

                        forced.append((pe[v], need[v]))

                    # Виявлення точки артикуляції.
                    if (
                        not parity
                        and parent[p] >= 0
                        and low[v] >= tin[p]
                    ):
                        return None

                    low[p] = min(low[p], low[v])
                    need[p] ^= need[v]

        return forced

    def global_checks(self):
        # Глобальні перевірки дорожчі за локальні.
        # Тому запускаємо їх періодично, а не після кожного окремого ребра.
        # Максимум 4 проходи за один виклик.
        # Парність може визначити додаткові ребра.
        # Обмеження проходів впливає лише на швидкість, а не на повноту пошуку.

        for _ in range(4):

            if self.graph_check(False) is None:
                return False

            forced = self.graph_check(True)

            if forced is None:
                return False

            if not forced:
                return True

            queue = []

            for e, value in forced:
                if not self.assign(e, value, queue):
                    return False

            if not self.propagate(queue):
                return False

        return True

    def solve(self):
        # Основний алгоритм другої частини:
        # Backtracking + Constraint Propagation
        # + Bucket MRV + Rollback DSU
        # + Connectivity Pruning + Bridge Detection
        # + Parity Pruning + Trail.
        #
        # Задача пошуку гамільтонового циклу (Hamiltonian Cycle) є NP-повною в загальному випадку для графів-сіток.
        # Тому основна мета оптимізації — зменшити кількість гілок пошуку та вартість перевірки кожної гілки.
        # Замість шести можливих форм перебираємо два можливих стани ребра.
        # Bucket MRV усуває повний перебір вершин під час вибору наступного стану.
        # Rollback DSU усуває необхідність запускати BFS для кожної перевірки утворення циклу.
        # Явний стек дозволяє уникнути обмеження глибини рекурсії.
        #
        # K — кількість невідомих ребер після Part 1.
        # N — кількість клітинок плати.
        # Найгірший час: O(2^K * N * log N).
        #
        # Експоненційна складність залишається, але відсікання скорочує простір пошуку.

        if self.n < 4 or self.n % 2:
            raise ValueError('Єдиний цикл неможливий')

        queue = list(range(self.n))

        for e, value in enumerate(self.initial):
            if value != -1:
                if not self.assign(e, value, queue):
                    raise ValueError(
                        'Єдиний цикл неможливий'
                    )

        if (
            not self.propagate(queue)
            or not self.global_checks()
        ):
            raise ValueError('Єдиний цикл неможливий')

        self.trail.clear()

        stack = []
        attempts = 0
        ok = True

        while True:

            if ok:

                # Bucket MRV: вибір наступної вершини без лінійного проходу по всій платі.
                v = next(
                    (
                        self.buckets[b][-1]
                        for b in (2, 3, 6)
                        if self.buckets[b]
                    ),
                    -1
                )

                if v < 0:

                    # Усі вершини повинні мати ступінь 2 та належати одній компоненті зв'язності.
                    if (
                        all(d == 2 for d in self.on)
                        and self.size[self.root(0)] == self.n
                    ):
                        return self.state

                    ok = False

                else:

                    # Двійкове розгалуження: ребро є або його немає.
                    # Спочатку пробуємо приєднати більшу компоненту.
                    # Це евристика порядку пошуку.

                    e = max(
                        (
                            e
                            for e, w, _ in self.adj[v]
                            if self.state[e] == -1
                        ),
                        key=lambda e: sum(
                            self.size[self.root(w)]
                            for w in self.edges[e]
                        )
                    )

                    stack.append((
                        len(self.trail), e, 1
                    ))

            # Backtracking: повертаємося до останньої точки вибору в разі суперечності.

            while stack:
                mark, e, value = stack.pop()

                self.undo(mark)

                if value == 1:
                    stack.append((mark, e, 0))

                queue = []
                attempts += 1

                ok = (
                    self.assign(e, value, queue)
                    and self.propagate(queue)
                )

                # Періодична глобальна перевірка. Частота є евристичним параметром.

                if ok and attempts % 64 == 0:
                    ok = self.global_checks()

                if ok:
                    break

            else:
                raise ValueError(
                    'Єдиний цикл не знайдено'
                )


def part_two(edges, adj, state, factors):
    # Використовуємо результат першої частини.
    # Уже визначені ребра не потрібно перебирати.
    # Спеціалізований розв'язувач знаходить єдиний замкнений контур для всієї плати.

    repaired = Solver(edges, adj, state).solve()

    return print_time(repaired, adj, factors)


def main():
    board = read_board('2026/day9/input.txt')

    edges, adj, factors, state = prepare(board)

    result, state = part_one(edges, adj, state, factors)

    print('Part 1:', result)
    print('Part 2:', part_two(edges, adj, state, factors))


if __name__ == '__main__':
    main()
    