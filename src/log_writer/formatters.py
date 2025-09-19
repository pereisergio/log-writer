from datetime import datetime
from json import dumps
from logging import Formatter, LogRecord
from shutil import get_terminal_size
from typing import Any, ClassVar, override

LOG_RECORD_KEYS = [
    "name",
    "msg",
    "args",
    "levelname",
    "levelno",
    "pathname",
    "filename",
    "module",
    "exc_info",
    "exc_text",
    "stack_info",
    "lineno",
    "funcName",
    "created",
    "msecs",
    "relativeCreated",
    "thread",
    "threadName",
    "processName",
    "process",
    "taskName",
]

LOG_RECORDS_EXTENDED_KEYS = [*LOG_RECORD_KEYS, "message"]


class JSONLogFormatter(Formatter):
    def __init__(self, include_keys: list[str] | None = None) -> None:
        super().__init__(
            fmt=None,
            datefmt="%Y-%m-%dT%H:%M:%S%z",
            style="%",
            validate=False,
        )
        self.include_keys = (
            include_keys if include_keys is not None else LOG_RECORDS_EXTENDED_KEYS
        )

    @override
    def format(self, record: LogRecord) -> str:
        dict_record: dict[str, Any] = {
            key: getattr(record, key)
            for key in self.include_keys
            if getattr(record, key, None) is not None
            and key in LOG_RECORDS_EXTENDED_KEYS
        }

        if "created" in dict_record:
            dict_record["created"] = self.formatTime(record)

        if "message" in self.include_keys:
            dict_record["message"] = record.getMessage()

        if "exc_info" in dict_record and record.exc_info:
            dict_record["exc_info"] = self.formatException(record.exc_info)

        if "stack_info" in dict_record and record.stack_info:
            dict_record["stack_info"] = self.formatStack(record.stack_info)

        for key, val in vars(record).items():
            if key in LOG_RECORDS_EXTENDED_KEYS:
                continue

            dict_record[key] = val

        return dumps(dict_record, default=str, ensure_ascii=False)

    @override
    def formatTime(self, record: LogRecord, datefmt: str | None = None) -> str:
        date = datetime.fromtimestamp(record.created).astimezone()

        if datefmt:
            return date.strftime(datefmt)

        return date.isoformat()


class ColorFormatter(Formatter):
    COLORS: ClassVar[dict[str, str]] = {
        "DEBUG": "\033[36m",  # Ciano
        "INFO": "\033[32m",  # Verde
        "WARNING": "\033[33m",  # Amarelo
        "ERROR": "\033[31m",  # Vermelho
        "CRITICAL": "\033[41m",  # Fundo vermelho
    }

    RESET = "\033[0m"
    CINZA = "\033[2m"

    def format(self, record: LogRecord) -> str:
        record.levelname = f"[{record.levelname}]".ljust(10)
        color = self.COLORS.get(record.levelname.strip("[] "), "")

        # Obter largura do terminal dinamicamente
        terminal_width = get_terminal_size().columns

        # Formatar as partes
        timestamp = f"[{datetime.fromtimestamp(record.created).strftime('%X')}]"
        level = record.levelname
        message = record.getMessage()
        module_info = f"{record.module}:{record.lineno}"

        # Calcular espaço disponível
        left_part = f"{timestamp} {level} {message}"
        available_space = terminal_width - len(left_part) - len(module_info) - 1

        # Adicionar espaçamento dinâmico
        spaces = " " * max(1, available_space)
        formatted = (
            f"{color}{left_part}{self.RESET}"
            f"{spaces}"
            f"{self.CINZA}{module_info}{self.RESET}"
        )

        return f"{formatted}"
