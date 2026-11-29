import logging

from extract import extract_markets
from transform import transform_markets
from load import load_data

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("pipeline")


def run():
    log.info("Pipeline started")
    raw = extract_markets(100)
    log.info("Extracted %d coins", len(raw))

    dim_asset, dim_time, fact, quarantine = transform_markets(raw)
    log.info("Transformed: %d clean, %d quarantined", len(fact), len(quarantine))

    loaded = load_data(dim_asset, dim_time, fact)
    log.info("%d rows loaded, %d rows quarantined", loaded, len(quarantine))
    log.info("Pipeline finished")


if __name__ == "__main__":
    run()