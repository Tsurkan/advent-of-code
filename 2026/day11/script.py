def read_program(filename):
    # Parsing (синтаксичний розбір).
    # Перетворюємо текстові інструкції на кортежі: (operation, value, condition, threshold).
    # Відокремлюємо розбір програми від її виконання, щоб використовувати ті самі інструкції в обох частинах задачі.
    #
    # N — кількість інструкцій.
    # L — загальна довжина вхідного тексту.
    # Час: O(L), пам'ять: O(N).

    program = []

    with open(filename, encoding='utf-8') as file:
        for line in file:

            tokens = line.split()

            if not tokens:
                continue

            # Визначаємо тип арифметичної операції:
            # acc = acc + X
            # acc = X - acc

            if tokens[2] == 'acc':
                operation = '+'
                value = int(tokens[4])
            else:
                operation = '-'
                value = int(tokens[2])

            # None означає безумовну інструкцію.

            condition = None
            threshold = None

            if len(tokens) == 9:
                condition = tokens[7]
                threshold = int(tokens[8])

            program.append((
                operation,
                value,
                condition,
                threshold
            ))

    return program


def execute(program, acc):
    # Послідовно виконуємо всі інструкції.
    # Кожна інструкція залежить лише від поточного значення акумулятора та власних параметрів.
    # Не потрібно зберігати історію значень, використовувати пошук або рекурсію.
    # Час: O(N).
    # Додаткова пам'ять: O(1).

    for operation, value, condition, threshold in program:

        # Перевіряємо строгі умови виконання.
        # Якщо acc дорівнює threshold, умовна інструкція не виконується.

        if condition == '<' and acc >= threshold:
            continue

        if condition == '>' and acc <= threshold:
            continue

        if operation == '+':
            acc += value
        else:
            acc = value - acc

    return acc


def part_one(program):
    # Виконуємо програму з початковим значенням 2026.
    return execute(program, 2026)


def merge_intervals(intervals):
    # Алгоритм: Interval Merging (об'єднання інтервалів).
    # Вхідні інтервали вже впорядковані за зростанням.
    # Об'єднуємо інтервали, які перетинаються або містять сусідні цілі числа.
    # Наприклад:
    # [(1, 3), (4, 7), (10, 12)]
    # перетворюється на:
    # [(1, 7), (10, 12)].
    #
    # Це забезпечує компактне представлення множини та усуває повторний підрахунок значень.
    # Сортування не потрібне, оскільки порядок інтервалів зберігається під час перетворень.
    #
    # M — кількість інтервалів.
    # Час: O(M), пам'ять: O(M).

    merged = []

    for left, right in intervals:

        if merged and left <= merged[-1][1] + 1:

            previous_left, previous_right = merged[-1]

            merged[-1] = (
                previous_left,
                max(previous_right, right)
            )

        else:
            merged.append((left, right))

    return merged


def reverse_instruction(intervals, instruction):
    # Алгоритм: Preimage Computation (обчислення прообразу функції).
    # Знаходимо всі значення акумулятора, які до виконання поточної інструкції могли привести до заданих інтервалів.
    # Для умовної інструкції існують дві гілки:
    # 1. Інструкція виконувалася: застосовуємо обернену операцію та перевіряємо виконання початкової умови.
    # 2. Інструкція не виконувалася: значення акумулятора не змінилося, але початкова умова має бути хибною.
    # Замість перебору окремих чисел працюємо з цілими інтервалами (Interval Arithmetic).
    #
    # M — кількість поточних інтервалів.
    # Час: O(M), пам'ять: O(M).

    operation, value, condition, threshold = instruction

    applied = []
    skipped = []

    for left, right in intervals:

        # Обернені арифметичні операції:
        # new_acc = old_acc + X  ->  old_acc = new_acc - X
        # new_acc = X - old_acc  ->  old_acc = X - new_acc
        #
        # Повторне застосування тієї самої операції відновлює початкове значення:
        # X - (X - acc) = acc

        if operation == '+':
            new_left = left - value
            new_right = right - value
        else:
            new_left = value - right
            new_right = value - left

        # Обмежуємо обидві гілки відповідно до початкової умови інструкції.
        # Оскільки працюємо з цілими числами:
        # acc < Y  еквівалентно acc <= Y - 1
        # acc > Y  еквівалентно acc >= Y + 1

        if condition == '<':

            # Інструкція виконувалася: acc < Y.
            new_right = min(new_right, threshold - 1)

            # Інструкція пропускалася: acc >= Y.
            left = max(left, threshold)

        elif condition == '>':

            # Інструкція виконувалася: acc > Y.
            new_left = max(new_left, threshold + 1)

            # Інструкція пропускалася: acc <= Y.
            right = min(right, threshold)

        # Зберігаємо лише непорожні інтервали.
        # Якщо ліва межа більша за праву, відповідна гілка не має розв'язків.

        if new_left <= new_right:
            applied.append((new_left, new_right))

        if condition is not None and left <= right:
            skipped.append((left, right))

    # Оптимізація: збереження порядку інтервалів.
    # Додавання або віднімання константи зберігає порядок інтервалів.
    # Віднімання змінної від константи (X - acc) повністю обертає їх порядок.
    # Тому достатньо reverse() за O(M), замість сортування за O(M * log M).

    if operation == '-':
        applied.reverse()

    # Гілки виконання та пропуску інструкції належать різним частинам числової прямої.
    # Для acc < Y: applied розташовані перед skipped.
    # Для acc > Y: skipped розташовані перед applied.
    # Завдяки цьому об'єднуємо два списки без додаткового сортування.

    if condition == '>':
        return merge_intervals(skipped + applied)

    return merge_intervals(applied + skipped)


def part_two(program):
    # Основний алгоритм: Reverse Simulation + Preimage Computation + Interval Compression.
    # Починаємо з відомого кінцевого значення 2026 та обробляємо інструкції у зворотному порядку.
    # Після кожної інструкції отримуємо точну множину можливих попередніх значень акумулятора.
    # Чому не використовуємо Brute Force:
    # Ідентифікатори можуть бути довільними цілими числами, зокрема від'ємними. Межі пошуку невідомі.
    # Зворотна симуляція не потребує визначення діапазону пошуку та гарантує знаходження всіх можливих початкових значень.
    # Чому використовуємо інтервали замість set:
    # Один інтервал може представляти мільйони послідовних чисел без їх явного зберігання.
    # Це зменшує обсяг пам'яті та кількість арифметичних операцій для щільних множин.
    #
    # N — кількість інструкцій.
    # M — максимальна кількість інтервалів на будь-якому етапі зворотної симуляції.
    # Час: O(N * M).
    # Додаткова пам'ять: O(M).
    #
    # У найгіршому випадку кількість інтервалів може експоненційно зростати, оскільки кожна умовна інструкція має дві можливі гілки.
    # Однак об'єднання сусідніх інтервалів дозволяє уникнути явного перебору чисел.

    intervals = [(2026, 2026)]

    for instruction in reversed(program):

        intervals = reverse_instruction(
            intervals,
            instruction
        )

        # Якщо можливих попередніх значень немає, подальша зворотна симуляція не потрібна.

        if not intervals:
            return 0

    # Підраховуємо кількість цілих чисел у всіх неперетинних інтервалах.
    # Кількість чисел в інтервалі [a, b]: b - a + 1.
    # Не створюємо список усіх ідентифікаторів, оскільки за умовою потрібна лише їх кількість.
    # Час: O(M).
    # Додаткова пам'ять: O(1).

    return sum(
        right - left + 1
        for left, right in intervals
    )


def main():
    program = read_program('2026/day11/input.txt')

    print('Part 1:', part_one(program))
    print('Part 2:', part_two(program))


if __name__ == '__main__':
    main()
    