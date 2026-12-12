COLORS = "roygbv"
CYCLE = len(COLORS)


def part_one(filename):
    # Якщо індекс наступного кольору менший або дорівнює
    # поточному, робот переходить до наступного циклу.
    # Відстань = кількість циклів * 6 + кінцева позиція.
    # Часова складність: O(n).
    # Додаткова просторова складність: O(1), без буфера файлу.

    current = 0
    cycles = 0
    count = 0
    last = CYCLE

    with open(filename, "r") as file:
        for line in file:
            for color in line.strip():
                target = COLORS.index(color)

                if target <= current:
                    cycles += 1

                # Зберігаємо найменший ненульовий індекс кольору для другої частини.
                if 0 < target < last:
                    last = target

                current = target
                count += 1

    return cycles * CYCLE + current, count, last


def part_two(count, last):
    # Алгоритм: жадібний (Greedy Algorithm).
    # Кольори обробляються у зворотному циклічному порядку.
    # Кожна команда дає максимум 6 кроків.
    # Сумарна втрата від переходів між різними кольорами залежить лише від останнього кольору.
    # Перестановка та повторний перебір команд не потрібні.
    # Часова складність: O(1).
    # Просторова складність: O(1).

    return count * CYCLE - (CYCLE - last)


def main():
    distance, count, last = part_one("2026/day2/input.txt")

    print("Part 1:", distance)
    print("Part 2:", part_two(count, last))


if __name__ == "__main__":
    main()