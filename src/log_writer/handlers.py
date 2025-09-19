from datetime import datetime
from logging.handlers import TimedRotatingFileHandler
from typing import Any

# ruff: noqa: ANN401


class DailyJSONFileHandler(TimedRotatingFileHandler):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        # Sempre salva com nome do dia
        today = datetime.now().strftime("log_%Y-%m-%d.jsonl")
        kwargs["filename"] = f"logs/{today}"
        super().__init__(*args, **kwargs)
