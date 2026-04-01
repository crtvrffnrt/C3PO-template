from __future__ import annotations

import random
import time
from dataclasses import dataclass


@dataclass(slots=True)
class RetryPolicy:
    attempts: int = 3
    base_delay: float = 1.0
    max_delay: float = 8.0

    def sleep(self, attempt: int) -> None:
        delay = min(self.max_delay, self.base_delay * (2 ** max(0, attempt - 1)))
        delay += random.uniform(0, delay * 0.15)
        time.sleep(delay)
