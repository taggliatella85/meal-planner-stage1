import logging


def get_logger(name: str) -> logging.Logger:
    """Return a logger that prints the time, name, level and message."""
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    # Add the handler only once, or every message would be printed twice.
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s"))
        logger.addHandler(handler)

    return logger
