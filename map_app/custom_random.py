    # custom_random.py
import random

class CyclicRandomNoRecentRepeat:
    def __init__(self, size=17, avoid_last=10):
        self.size = size
        self.avoid_last = avoid_last
        self.history = []
        self.pool = list(range(size))
        random.shuffle(self.pool)
        self.index = 0

    def get_next(self):
        attempts = 0
        while attempts < 100:
            if self.index >= len(self.pool):
                random.shuffle(self.pool)
                self.index = 0
            value = self.pool[self.index]
            self.index += 1
            if value not in self.history[-self.avoid_last:]:
                self.history.append(value)
                return value
            attempts += 1

        value = random.randint(0, self.size - 1)
        self.history.append(value)
        return value
