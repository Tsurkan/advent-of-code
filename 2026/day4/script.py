MAX_LENGTH = 10
COLORS = "roygbv"


def read_barcodes(filename):
    # Зчитування штрихкодів.
    with open(filename, "r") as file:
        for line in file:
            barcode = line.strip()
            if barcode:
                yield barcode


def build_masks():
    # Попереднє обчислення бітових масок дільників.
    # Час: O(L log L), пам'ять: O(L), де L до 10 як виидно в файлі данних.

    masks = [0] * MAX_LENGTH

    for period in range(1, MAX_LENGTH):
        for distance in range(period, MAX_LENGTH, period):
            masks[distance] |= 1 << (period - 1)

    return masks


def minimum_period(barcode, masks):
    # Алгоритм: конфліктні пари та бітові маски.
    # Виключаємо всі періоди, що є дільниками відстані між різними відомими кольорами.
    # Час: O(n²), пам'ять: O(1) при n < 10.

    n = len(barcode)
    valid = (1 << n) - 1

    for i in range(n):
        if barcode[i] == "?":
            continue

        for j in range(i + 1, n):
            if barcode[j] == "?" or barcode[i] == barcode[j]:
                continue

            valid &= ~masks[j - i]

            if valid & (valid - 1) == 0:
                return valid.bit_length()

    return (valid & -valid).bit_length()


def part_one(filename):
    # Для коротких штрихкодів перебір пар ефективний.
    # Максимум 45 пар на штрихкод.
    # Час: O(M), пам'ять: O(1) при L < 10. M — кількість штрихкодів.

    masks = build_masks()
    total = 0

    for barcode in read_barcodes(filename):
        if len(barcode) > MAX_LENGTH:
            raise ValueError("Штрихкод занадто довгий")

        total += minimum_period(barcode, masks)

    return total


def build_color_masks(barcode):
    # Створюємо окрему бітову маску для кожного кольору.
    # Невідомі символи не належать до жодної маски.
    # Час: O(n), пам'ять: O(n).

    return [
        int("".join("1" if c == color else "0"
                    for c in barcode), 2)
        for color in COLORS
    ]


def find_conflicts(masks, n):
    # Алгоритм: бітові маски (Bitmasking).
    # Одночасно перевіряємо всі пари символів на заданій відстані без перебору окремих позицій.
    # Час: O(n * ceil(n / w)), пам'ять: O(n). w — кількість бітів у машинному слові.

    known = 0

    for mask in masks:
        known |= mask

    other_masks = [known ^ mask for mask in masks]
    conflicts = [False] * n

    for distance in range(1, n):
        for mask, other in zip(masks, other_masks):
            if (mask >> distance) & other:
                conflicts[distance] = True
                break

    return conflicts


def find_minimum_period(conflicts):
    # Алгоритм: решето періодів (Sieve).
    # Період допустимий, якщо жодна кратна йому відстань не містить конфліктів кольорів.
    # Час: O(n log n), додаткова пам'ять: O(1).

    n = len(conflicts)

    for period in range(1, n + 1):
        for distance in range(period, n, period):
            if conflicts[distance]:
                break
        else:
            return period

    return n


def part_two(filename):
    # Для довгого штрихкоду використовуємо бітові маски та решето замість перебору всіх пар.
    # Час: O(n * ceil(n / w) + n log n).
    # Пам'ять: O(n).

    barcode = "".join(read_barcodes(filename))
    n = len(barcode)

    if n == 0:
        return 0

    masks = build_color_masks(barcode)
    conflicts = find_conflicts(masks, n)

    return find_minimum_period(conflicts)


def main():
    filename = "2026/day4/input.txt"

    print("Part 1:", part_one(filename))
    print("Part 2:", part_two(filename))


if __name__ == "__main__":
    main()