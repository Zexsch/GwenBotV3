"""Used for configuration."""

import importlib.util
import os
from typing import ClassVar

env_file = os.getenv("ENV_FILE", ".env")

if importlib.util.find_spec("dotenv") is not None:
    from dotenv import load_dotenv

    load_dotenv(env_file)


class DiscordConfig:
    OWNER_ID: int = int(os.getenv("OWNER_ID", "0"))
    DEFAULT_CHANNEL: int = int(os.getenv("DEFAULT_CHANNEL", "0"))

    # Default channel that the sendshit 'command' sends to
    MESSAGE_CHANNEL: int = int(os.getenv("MESSAGE_CHANNEL", "0"))

    PREFIX: str = "+"  # Default bot prefix

    UPLOAD_SERVERS: ClassVar[list[int]] = [
        int(server) for server in os.getenv("UPLOAD_SERVERS", "").split(",")
    ]


# pylint: disable=too-few-public-methods
class DatabaseConfig:
    """Config for the database."""

    DB_USER = os.getenv("DB_USER")
    DB_PASS = os.getenv("DB_PASS")
    DB_HOST = os.getenv("DB_HOST")
    DB_PORT = os.getenv("DB_PORT", "3306")
    DB_NAME = os.getenv("DB_NAME")
