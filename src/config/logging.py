import sys
from loguru import logger


def setup_logging(debug: bool = False) -> None:
    """Configure loguru with structured, colored output."""
    logger.remove()  # Remove default handler

    log_level = "DEBUG" if debug else "INFO"

    # Console output — colored and readable
    logger.add(
        sys.stdout,
        level=log_level,
        format=(
            "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
            "<level>{message}</level>"
        ),
        colorize=True,
    )

    # File output — JSON structured for production
    logger.add(
        "logs/app.log",
        level="INFO",
        format="{time} | {level} | {name}:{function}:{line} | {message}",
        rotation="10 MB",
        retention="7 days",
        compression="zip",
        serialize=False,
    )

    logger.info("Logging initialized", level=log_level)


__all__ = ["logger", "setup_logging"]
