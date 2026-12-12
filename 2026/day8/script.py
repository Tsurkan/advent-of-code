OFFSET = 100000000000000


def read_data(filename):
    # Зчитуємо початковий рядок (seed), позицію початку пароля та його довжину.

    with open(filename, encoding="utf-8") as file:
        seed = file.readline().split(":")[1].strip()
        start = int(file.readline().split(":")[1])
        length = int(file.readline().split(":")[1])

    return seed, start, length


def find_step(index, seed_length):
    # Алгоритм: бінарний пошук (Binary Search).
    #
    # На кожному кроці N додається N символів.
    # Довжина рядка після N кроків визначається за формулою трикутних чисел:
    # S(N) = seed_length + N * (N + 1) // 2.
    #
    # Бінарний пошук визначає, на якому кроці було додано символ із заданим індексом.
    # Цілочисельна арифметика гарантує точність навіть для дуже великих індексів.
    #
    # Час: O(log P), додаткова пам'ять: O(1).

    left = 1
    right = index - seed_length + 1

    while left < right:
        middle = (left + right) // 2
        size = seed_length + middle * (middle + 1) // 2

        if size > index:
            right = middle
        else:
            left = middle + 1

    return left


def find_character(seed, index):
    # Алгоритм: зворотне відображення індексів (Reverse Index Mapping).
    #
    # Кожен доданий символ є копією символу, який уже існував у рядку на попередньому кроці.
    # Тому замість генерації всього рядка знаходимо попередній індекс потрібного символу.
    # Повторюємо, доки індекс не належатиме seed.
    # На кожній ітерації великий індекс зменшується приблизно до порядку його квадратного кореня.
    #
    # Кількість зворотних переходів: O(log log P).
    # Сумарний час бінарних пошуків: O(log P).
    # Додаткова пам'ять: O(1).
    # Ітеративний підхід не потребує рекурсії та кешу.

    seed_length = len(seed)

    while index >= seed_length:
        step = find_step(index, seed_length)

        # Довжина рядка перед додаванням нового блоку.
        previous_length = (
            seed_length + step * (step - 1) // 2
        )

        # Позиція символу всередині доданого блоку.
        offset = index - previous_length

        # Відновлюємо попередній індекс, враховуючи зворотний порядок копіювання.
        index = 2 * step - 2 - offset

    return seed[index]


def find_password(seed, start, length):
    # Звичайна генерація рядка потребує O(P) часу та O(P) пам'яті навіть зі змінюваним буфером.
    # Для позиції 10^14 знадобилося б близько 100 ТБ пам'яті за умови одного байта на символ.
    # Зворотне відображення індексів дозволяє обчислювати лише потрібні символи пароля, не створюючи повний розширений рядок.
    #
    # P — кінцева позиція пароля.
    # L — довжина пароля.
    # Часова складність: O(L * log P).
    # Просторова складність: O(L) для результату.

    password = []

    for index in range(start - 1, start - 1 + length):
        password.append(find_character(seed, index))

    return "".join(password)


def part_one(seed, start, length):
    return find_password(seed, start, length)


def part_two(seed, start, length):
    # Збільшуємо початкову позицію на 10^14.

    return find_password(seed, start + OFFSET, length)


def main():
    seed, start, length = read_data("2026/day8/input.txt")

    print("Part 1:", part_one(seed, start, length))
    print("Part 2:", part_two(seed, start, length))


if __name__ == "__main__":
    main()