MAX_VALUE = 9999
MAX_PRESSES = 3


def read_buttons(filename):
    # Попередній розбір команд.
    # Уникаємо повторного аналізу рядків під час пошуку.

    buttons = []

    with open(filename, "r") as file:
        for button in file.read().split():
            command = button[1:-1]

            if command in ("oct", "bksp"):
                buttons.append((command, None))

            elif command.startswith("*"):
                buttons.append(("*", int(command[1:])))

            elif command.startswith("/"):
                buttons.append(("/", int(command[1:])))

            elif "->" in command:
                buttons.append(("replace", command.split("->")))

            else:
                buttons.append(("append", (
                    10 ** len(command), int(command)
                )))

    return buttons


def press_button(value, button):
    # Додавання цифр виконуємо арифметично, щоб уникнути зайвого перетворення на рядок.

    operation, argument = button

    if operation == "oct":
        return int(oct(value)[2:])

    if operation == "bksp":
        return value // 10

    if operation == "*":
        return value * argument

    if operation == "/":
        return value // argument

    if operation == "replace":
        old, new = argument
        return int(str(value).replace(old, new))

    factor, number = argument
    return value * factor + number


def part_one(buttons):
    # Алгоритм: пошук у ширину (BFS).
    # Кожен рівень відповідає одному натисканню.
    # Множина усуває повторні стани, оскільки вони вже досягнуті за меншу кількість натискань.
    # Суму обчислюємо під час знаходження нових станів.
    #
    # B — кількість кнопок.
    # Час: O(B³), пам'ять: O(B³).

    visited = {0}
    current = {0}
    total = 0

    for _ in range(MAX_PRESSES):
        next_level = set()

        for value in current:
            for button in buttons:
                result = press_button(value, button)

                if result not in visited:
                    visited.add(result)
                    next_level.add(result)
                    total += result

        current = next_level

        if not current:
            break

    return total


def part_two(buttons):
    # Алгоритм: BFS та пряме індексування (Direct Addressing).
    # Використовуємо bytearray замість хеш-таблиці, оскільки значення обмежені діапазоном 0–9999.
    # Кожен доступний стан обробляємо лише один раз.
    # Пошук завершується, коли нових станів більше немає.
    #
    # B — кількість кнопок.
    # V — кількість досяжних станів.
    # R — кількість можливих станів (10000).
    # Час: O(R + V * B), пам'ять: O(R).

    visited = bytearray(MAX_VALUE + 1)
    visited[0] = 1

    queue = [0]
    total = 0

    for value in queue:
        for button in buttons:
            result = press_button(value, button)

            # Ігноруємо переповнення екрана та вже відвідані стани.
            if 0 <= result <= MAX_VALUE and not visited[result]:
                visited[result] = 1
                queue.append(result)
                total += result

    return total


def main():

    buttons = read_buttons("2026/day5/input.txt")

    print("Part 1:", part_one(buttons))
    print("Part 2:", part_two(buttons))


if __name__ == "__main__":
    main()