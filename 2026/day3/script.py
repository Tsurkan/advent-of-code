def part_one(filename):
    # Алгоритм: бітові маски (Bitmasking).
    # Перевіряємо всі горизонтальні позиції одночасно, використовуючи побітовий AND та зсув.
    # Пропускаємо порожні та несумісні рядки.

    rows = []
    width = 0

    with open(filename, "r") as file:
        for line in file:
            line = line.strip()

            if not line:
                continue

            width = len(line)
            rows.append(
                int(line.replace("#", "1").replace(".", "0"), 2)
            )

    height = len(rows)
    max_side = min(height, width) - 1
    total = 0

    for top in range(height):
        if rows[top] == 0:
            continue

        limit = min(height, top + max_side + 1)

        for bottom in range(top + 1, limit):
            common = rows[top] & rows[bottom]

            if common == 0:
                continue

            distance = bottom - top

            total += (common & (common >> distance)).bit_count()

    return total


def part_two(filename):
    # Алгоритм: векторна геометрія (Vector Geometry).
    # Перебираємо пари дерев як можливі сторони квадрата.
    # Поворот вектора на 90° визначає дві інші вершини.
    # Не перебираємо порожні клітини, розміри та кути.
    #
    # H — висота, W — ширина карти, T — кількість дерев.
    # Час: O(H * W + T²).
    # Пам'ять: O(H * W + T).
    # Особливо ефективний для карт із малою щільністю дерев.

    grid = []
    trees = []

    with open(filename, "r") as file:
        for line in file:
            line = line.strip()

            if not line:
                continue

            y = len(grid)
            grid.append(line)

            for x, cell in enumerate(line):
                if cell == "#":
                    trees.append((x, y))

    if not grid:
        return 0

    height = len(grid)
    width = len(grid[0])
    total = 0

    for ax, ay in trees:
        for bx, by in trees:

            # Вибираємо сторону, спрямовану праворуч і вниз або горизонтально праворуч.
            # Кожен квадрат буде врахований лише один раз.
            if bx <= ax or by < ay:
                continue

            dx = bx - ax
            dy = by - ay

            # Поворот вектора на 90°.
            cx = bx - dy
            cy = by + dx

            ex = ax - dy
            ey = ay + dx

            # Перевіряємо межі карти та наявність дерев.
            if (
                0 <= cx < width
                and 0 <= cy < height
                and 0 <= ex < width
                and 0 <= ey < height
                and grid[cy][cx] == "#"
                and grid[ey][ex] == "#"
            ):
                total += 1

    return total


def main():
    filename = "2026/day3/input.txt"

    print("Part 1:", part_one(filename))
    print("Part 2:", part_two(filename))


if __name__ == "__main__":
    main()