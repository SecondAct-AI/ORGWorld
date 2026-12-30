import random

RNG = random.Random("org")
_issued: set = set()


def reseed(key: str) -> None:
    RNG.seed(key)
    _issued.clear()


def hex_id(n: int) -> str:
    return "".join(RNG.choice("0123456789abcdef") for _ in range(n))


def choices(alphabet: str, n: int) -> str:
    return "".join(RNG.choice(alphabet) for _ in range(n))


def unique_randint(a: int, b: int) -> int:
    while True:
        n = RNG.randint(a, b)
        if n not in _issued:
            _issued.add(n)
            return n
