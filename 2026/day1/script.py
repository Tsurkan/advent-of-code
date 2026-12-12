def count_numbers(filename):
    counts = [0] * 1000

    with open(filename, "r") as file:
        for line in file:
            counts[int(line)] += 1

    return counts


def find_extremes(counts):
    max1 = max2 = max3 = -1
    min1 = min2 = min3 = -1

    for i, count in enumerate(counts):
        if count == 0:
            continue

        # Три максимума
        if max1 == -1 or count > counts[max1]:
            max1, max2, max3 = i, max1, max2
        elif max2 == -1 or count > counts[max2]:
            max2, max3 = i, max2
        elif max3 == -1 or count > counts[max3]:
            max3 = i

        # Три минимума
        if min1 == -1 or count < counts[min1]:
            min1, min2, min3 = i, min1, min2
        elif min2 == -1 or count < counts[min2]:
            min2, min3 = i, min2
        elif min3 == -1 or count < counts[min3]:
            min3 = i

    return max1, max2, max3, min1, min2, min3


def main():
    a, b, c, x, y, z = find_extremes(count_numbers("2026/day1/input.txt"))

    print("Part 1:", a * b * c)
    print("Part 2:", x * y * z)


if __name__ == "__main__":
    main()