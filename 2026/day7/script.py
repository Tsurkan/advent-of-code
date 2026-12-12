TARGET = "X"


def read_data(filename):
    # Час: O(M), пам'ять: O(M).
    # M — кількість інструкцій.

    data = []

    with open(filename, encoding="utf-8") as file:
        for line in file:
            if line.strip():
                name, instruction = line.strip().split(" is ")
                data.append((name, instruction.split()))

    return data


def part_one(data):
    # Алгоритм: пошук у глибину з мемоізацією (DFS + Memoization).
    #
    # Обчислюємо лише залежності, необхідні для SHOVEL.
    # Сторонні інструкції не обробляємо.
    # Кеш гарантує, що кожну потрібну локацію обчислюємо лише один раз.
    #
    # M — кількість інструкцій.
    # K — кількість необхідних локацій.
    # Час: O(M + K), пам'ять: O(M + K).

    locations = dict(data)
    cache = {}

    def resolve(name):
        if name in cache:
            return cache[name]

        tokens = locations[name]

        if tokens[0] == "at":
            x, y = map(int, tokens[1].split(","))

        elif tokens[0] == "between":
            x1, y1 = resolve(tokens[1])
            x2, y2 = resolve(tokens[3])

            x = (x1 + x2) // 2
            y = (y1 + y2) // 2

        else:
            dx, dy = map(int, tokens[0].split(","))
            x, y = resolve(tokens[2])

            x += dx
            y += dy

        cache[name] = (x, y)

        return cache[name]

    return resolve("SHOVEL")


def gcd(a, b):
    # Алгоритм Евкліда (Euclidean Algorithm).
    # Знаходимо найбільший спільний дільник.
    # Використовуємо для скорочення коефіцієнтів.
    # Час: O(log(min(a, b))) для додатних чисел.
    # Пам'ять: O(1).

    a, b = abs(a), abs(b)

    while b:
        a, b = b, a % b

    return a


def normalize(row, x, y):
    # Скорочуємо всі коефіцієнти рівняння на їх НСД.
    # Це стримує зростання чисел під час виключення.

    divisor = gcd(x, y)

    for value in row.values():
        divisor = gcd(divisor, value)

    if divisor > 1:
        row = {
            name: value // divisor
            for name, value in row.items()
        }

        x //= divisor
        y //= divisor

    return row, x, y


def build_equations(data):
    # Перетворюємо інструкції на лінійні рівняння:
    #
    # A is at x,y:
    # A = (x,y)
    #
    # A is dx,dy from B:
    # A - B = (dx,dy)
    #
    # A is between B and C:
    # 2*A - B - C = (0,0)
    #
    # Кожне рівняння має не більше трьох змінних.
    # Використовуємо розріджене представлення, а не повну матрицю з великою кількістю нулів.
    # Час: O(M), пам'ять: O(M).

    equations = {}

    for name, tokens in data:

        if tokens[0] == "at":
            x, y = map(int, tokens[1].split(","))
            terms = [(name, 1)]

        elif tokens[0] == "between":
            x = y = 0

            terms = [
                (name, 2),
                (tokens[1], -1),
                (tokens[3], -1)
            ]

        else:
            x, y = map(int, tokens[0].split(","))

            terms = [
                (name, 1),
                (tokens[2], -1)
            ]

        row = {}

        for variable, coefficient in terms:
            row[variable] = (
                row.get(variable, 0) + coefficient
            )

        row = {
            variable: coefficient
            for variable, coefficient in row.items()
            if coefficient != 0
        }

        if row:
            equations[len(equations)] = normalize(row, x, y)

        elif x or y:
            raise ValueError("Суперечлива система")

    return equations


def eliminate(equations, index, pivot_id, variable, queue):
    # Цілочисельне виключення змінної.
    # Використовуємо перехресне множення: R_new = a * R - b * P.
    #
    # Завдяки індексу обробляємо лише рівняння, у яких присутня відповідна змінна.
    # Не використовуємо дроби або округлення.

    pivot, px, py = equations.pop(pivot_id)
    a = pivot[variable]

    for name in pivot:
        index[name].remove(pivot_id)

    for i in list(index[variable]):
        row, x, y = equations.pop(i)
        b = row[variable]

        for name in row:
            index[name].remove(i)

        # Скорочуємо множники перед множенням.
        divisor = gcd(a, b)

        u = a // divisor
        v = b // divisor

        new = {
            name: u * coefficient
            for name, coefficient in row.items()
        }

        for name, coefficient in pivot.items():
            new[name] = (
                new.get(name, 0) - v * coefficient
            )

        # Нульові коефіцієнти не зберігаємо.
        new = {
            name: coefficient
            for name, coefficient in new.items()
            if coefficient != 0
        }

        x = u * x - v * px
        y = u * y - v * py

        # Перевіряємо рівняння без невідомих.
        if not new:
            if x or y:
                raise ValueError("Суперечлива система")

            continue

        equations[i] = normalize(new, x, y)

        for name in new:
            index[name].add(i)

        # Нове рівняння з однією невідомою можна обробити поширенням обмежень.
        if len(new) == 1:
            queue.append(i)


def part_two(data):
    # DFS + Memoization не підходить для X(( 
    #
    # Деякі локації, наприклад HMVF, не мають власного визначення, але є частиною рівнянь. Через це виникає Error під час пошуку.
    # Крім того, одна локація може мати декілька визначень. Звичайний словник перезаписує їх, втрачаючи важливі математичні обмеження.
    # DFS працює лише в напрямку залежностей, тоді як рівняння дозволяють обчислювати координати також у зворотному напрямку.
    #
    # Наприклад:
    # A = B + d  ->  B = A - d
    # A = (B + C) / 2  ->  B = 2*A - C
    #
    # Тому використовуємо комбінований алгоритм.
    #
    # Етап 1: поширення обмежень (Constraint Propagation).
    # Знаходимо рівняння з однією невідомою та підставляємо її значення в інші рівняння.
    # Використовуємо чергу та індекс залежностей, щоб не перебирати всю систему повторно.
    # Час: O(N + M), пам'ять: O(N + M).
    # Проте поширення обмежень може зупинитися, якщо всі рівняння мають декілька невідомих, навіть коли система має однозначний розв'язок.
    #
    # Етап 2: цільовий розріджений метод Гауса (Targeted Sparse Gaussian Elimination).
    # Виключаємо невідомі, зберігаючи X до моменту, коли його координати можна визначити.
    # Надаємо перевагу коротким рівнянням та змінним з малою кількістю входжень, щоб зменшити зростання розміру проміжних рівнянь.
    # Якщо після виключення з'являється рівняння з однією невідомою, повертаємося до етапу 1.
    #
    # N — кількість змінних. M — кількість рівнянь.
    # Найкращий випадок: Час: O(N + M), пам'ять: O(N + M).
    # Найгірший випадок: Час: O(M * N²), пам'ять: O(M * N).

    equations = build_equations(data)

    index = {}
    queue = []

    # Створюємо індекс входжень кожної змінної та початкову чергу простих рівнянь.
    for i, (row, _, _) in equations.items():

        for name in row:
            index.setdefault(name, set()).add(i)

        if len(row) == 1:
            queue.append(i)

    answer = None

    while equations:

        # Етап 1: поширення обмежень.
        for i in queue:

            if i not in equations:
                continue

            if len(equations[i][0]) != 1:
                continue

            row, x, y = equations[i]
            variable = next(iter(row))

            if variable == TARGET:
                answer = (x, y, row[variable])

            eliminate(
                equations, index, i, variable, queue
            )

        queue.clear()

        if not equations:
            break

        # Етап 2: цільовий розріджений метод Гауса.
        # Обираємо рівняння з найменшою кількістю змінних.
        i = min(
            equations,
            key=lambda j: len(equations[j][0])
        )

        row = equations[i][0]

        # Зберігаємо X та виключаємо змінну, яка має найменшу кількість входжень.
        variable = min(
            (v for v in row if v != TARGET),
            key=lambda v: len(index[v])
        )

        eliminate(
            equations, index, i, variable, queue
        )

    # Перевіряємо, чи координати X визначені однозначно.
    if answer is None:
        raise ValueError(
            "Координати X не визначені однозначно"
        )

    x, y, denominator = answer

    # Перевіряємо точність остаточних координат.
    if x % denominator or y % denominator:
        raise ValueError("Координати X не є цілими")

    return x // denominator, y // denominator


def main():
    data = read_data("2026/day7/input.txt")

    x, y = part_one(data)
    print("Part 1:", f"{x},{y}")

    x, y = part_two(data)
    print("Part 2:", f"{x},{y}")


if __name__ == "__main__":
    main()