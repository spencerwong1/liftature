"""Record each question in Langfuse. Does nothing if no Langfuse keys are set.

Only questions, retrieved passages and answers are sent: never the reader's details.
"""

import os
from contextlib import contextmanager
from functools import lru_cache

from langfuse import Langfuse, is_langfuse_span


@lru_cache(maxsize=1)
def _client() -> Langfuse | None:
    if not os.environ.get("LANGFUSE_PUBLIC_KEY"):
        return None
    # only our own steps: other libraries' automatic spans would count each Claude call twice
    return Langfuse(should_export_span=is_langfuse_span)


class _Off:
    def update(self, **_) -> None:
        pass


@contextmanager
def observe(name: str, **details):
    """Time one step. Call .update(output=...) on what this yields to record its result."""
    client = _client()  # Langfuse sends in the background, so it can't slow or break an answer
    if client is None:
        yield _Off()
        return
    with client.start_as_current_observation(name=name, **details) as step:
        yield step
