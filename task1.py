import random
import time
import sys
from collections import OrderedDict

# Налаштування кодування для виводу UTF-8 символів у консоль
try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass


N = 100_000
Q = 50_000
CACHE_CAPACITY = 1000


class LRUCache:
    """LRU-кеш фіксованої ємності поверх OrderedDict."""

    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache = OrderedDict()

    def get(self, key):
        if key not in self.cache:
            return -1
        self.cache.move_to_end(key)
        return self.cache[key]

    def put(self, key, value):
        self.cache[key] = value
        self.cache.move_to_end(key)
        if len(self.cache) > self.capacity:
            self.cache.popitem(last=False)


lru = LRUCache(CACHE_CAPACITY)


def range_sum_no_cache(array, left, right):
    return sum(array[left:right + 1])


def update_no_cache(array, index, value):
    array[index] = value


def range_sum_with_cache(array, left, right):
    key = (left, right)
    cached = lru.get(key)
    if cached != -1:
        return cached
    result = sum(array[left:right + 1])
    lru.put(key, result)
    return result


def update_with_cache(array, index, value):
    array[index] = value
    # інвалідація: викидаємо з кешу всі діапазони, що містять змінений index
    for left, right in list(lru.cache):
        if left <= index <= right:
            del lru.cache[(left, right)]


def make_queries(n, q, hot_pool=30, p_hot=0.95, p_update=0.03):
    hot = [(random.randint(0, n // 2), random.randint(n // 2, n - 1))
           for _ in range(hot_pool)]
    queries = []
    for _ in range(q):
        if random.random() < p_update:        # ~3% запитів — Update
            idx = random.randint(0, n - 1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else:                                 # ~97% — Range
            if random.random() < p_hot:       # 95% — «гарячі» діапазони
                left, right = random.choice(hot)
            else:                             # 5% — випадкові діапазони
                left = random.randint(0, n - 1)
                right = random.randint(left, n - 1)
            queries.append(("Range", left, right))
    return queries


if __name__ == "__main__":
    array = [random.randint(1, 100) for _ in range(N)]
    queries = make_queries(N, Q)

    arr_no_cache = array.copy()
    start = time.perf_counter()
    for query in queries:
        if query[0] == "Range":
            range_sum_no_cache(arr_no_cache, query[1], query[2])
        else:
            update_no_cache(arr_no_cache, query[1], query[2])
    no_cache_time = time.perf_counter() - start

    arr_cache = array.copy()
    start = time.perf_counter()
    for query in queries:
        if query[0] == "Range":
            range_sum_with_cache(arr_cache, query[1], query[2])
        else:
            update_with_cache(arr_cache, query[1], query[2])
    cache_time = time.perf_counter() - start

    speedup = no_cache_time / cache_time if cache_time else float("inf")
    print(f"Без кешу : {no_cache_time:6.2f} c")
    print(f"LRU-кеш  : {cache_time:6.2f} c  (прискорення ×{speedup:.1f})")
