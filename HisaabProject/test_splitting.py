from splitting import *


print("\nEqual Split")
print(split_equal(
    1000,
    [1, 2, 3]
))

print("\n100 Among 7")
print(split_equal(
    100,
    [1, 2, 3, 4, 5, 6, 7]
))

print("\n0.05 Among 3")
print(split_equal(
    0.05,
    [1, 2, 3]
))

print("\n70/30 Split")
print(split_percent(
    1000,
    {
        1: 70,
        2: 30
    }
))

print("\nExact Split")
print(split_exact(
    1000,
    {
        1: 600,
        2: 400
    }
))