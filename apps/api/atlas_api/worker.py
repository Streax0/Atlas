from __future__ import annotations

import logging
import time

from atlas_api.documents_pipeline import drain_jobs

logger = logging.getLogger("atlas.worker")

POLL_SECONDS = 2.0
ERROR_BACKOFF_SECONDS = 5.0


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    logger.info("Atlas worker started")
    while True:
        try:
            processed = drain_jobs()
        except Exception:
            logger.exception("Job drain failed")
            time.sleep(ERROR_BACKOFF_SECONDS)
            continue
        if processed == 0:
            time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    main()
