import random
import time
import sys
from typing import Dict
from collections import deque

# Налаштування кодування для виводу UTF-8 символів у консоль
try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass



class SlidingWindowRateLimiter:
    def __init__(self, window_size: int = 10, max_requests: int = 1):
        self.window_size = window_size
        self.max_requests = max_requests
        self.history: Dict[str, deque] = {}

    def _cleanup_window(self, user_id: str, current_time: float) -> None:
        if user_id not in self.history:
            return
        window = self.history[user_id]
        # прибираємо позначки часу, що вийшли за межі активного вікна
        while window and current_time - window[0] >= self.window_size:
            window.popleft()
        # користувач без активних повідомлень видаляється зі структури
        if not window:
            del self.history[user_id]

    def can_send_message(self, user_id: str) -> bool:
        self._cleanup_window(user_id, time.time())
        return len(self.history.get(user_id, ())) < self.max_requests

    def record_message(self, user_id: str) -> bool:
        current_time = time.time()
        self._cleanup_window(user_id, current_time)
        if len(self.history.get(user_id, ())) < self.max_requests:
            self.history.setdefault(user_id, deque()).append(current_time)
            return True
        return False

    def time_until_next_allowed(self, user_id: str) -> float:
        current_time = time.time()
        self._cleanup_window(user_id, current_time)
        window = self.history.get(user_id)
        if not window or len(window) < self.max_requests:
            return 0.0
        # вікно звільниться, коли найстаріше повідомлення «випаде» з нього
        return max(0.0, window[0] + self.window_size - current_time)


# Демонстрація роботи
def test_rate_limiter():
    # Створюємо rate limiter: вікно 10 секунд, 1 повідомлення
    limiter = SlidingWindowRateLimiter(window_size=10, max_requests=1)

    # Симулюємо потік повідомлень від користувачів (послідовні ID від 1 до 20)
    print("\n=== Симуляція потоку повідомлень ===")
    for message_id in range(1, 11):
        # Симулюємо різних користувачів (ID від 1 до 5)
        user_id = message_id % 5 + 1

        result = limiter.record_message(str(user_id))
        wait_time = limiter.time_until_next_allowed(str(user_id))

        print(f"Повідомлення {message_id:2d} | Користувач {user_id} | "
              f"{'✓' if result else f'× (очікування {wait_time:.1f}с)'}")

        # Випадкова затримка від 0.1 до 1 секунди
        time.sleep(random.uniform(0.1, 1.0))

    # Чекаємо, поки вікно очиститься
    print("\nОчікуємо 4 секунди...")
    time.sleep(4)

    print("\n=== Нова серія повідомлень після очікування ===")
    for message_id in range(11, 21):
        user_id = message_id % 5 + 1
        result = limiter.record_message(str(user_id))
        wait_time = limiter.time_until_next_allowed(str(user_id))
        print(f"Повідомлення {message_id:2d} | Користувач {user_id} | "
              f"{'✓' if result else f'× (очікування {wait_time:.1f}с)'}")
        time.sleep(random.uniform(0.1, 1.0))


if __name__ == "__main__":
    test_rate_limiter()
