"""Application entry point for the MLBB AI Auto Caster scaffold."""

import logging

logger = logging.getLogger(__name__)


def main() -> None:
    """Start the application scaffold."""
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    logger.info("MLBB AI Auto Caster project foundation is ready; no caster logic is implemented yet.")


if __name__ == "__main__":
    main()
