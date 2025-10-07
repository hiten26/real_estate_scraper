
from real_estate_scraper.scraper.ohne_makler_scraper import OhneMaklerScraper
from real_estate_scraper.scraper.von_poll_scraper import VonPollScraper
from real_estate_scraper.utils.clean_data import get_all_fields
import logging
from datetime import datetime
import os
import json

# Simple logging to console
logging.basicConfig(level=logging.INFO, format='[%(asctime)s] %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def run_all_scrapers():
    logger.info("Starting the real estate scraping pipeline.")
    scrapers = [OhneMaklerScraper(), VonPollScraper()]
    all_listings = []

    for scraper in scrapers:
        scraper_name = scraper.__class__.__name__
        logger.info(f"Running scraper: {scraper_name}")
        try:
            listings = scraper.fetch_listings()
            logger.info(f"{scraper_name} returned {len(listings)} listings.")
            all_listings.extend(listings)
        except Exception as e:
            logger.exception(f"Error during scraping with {scraper_name}: {e}")

    # Unify columns (optional: fill missing fields with None)
    unified_fields = get_all_fields([all_listings])
    unified_listings = []
    for listing in all_listings:
        unified = {field: listing.get(field, None) for field in unified_fields}
        unified_listings.append(unified)

    # Save to timestamped JSON file
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    # Always use a relative path for Docker volume mapping
    output_dir = os.path.join(os.path.dirname(__file__), "scraped_data")
    os.makedirs(output_dir, exist_ok=True)
    json_file_path = os.path.join(output_dir, f"listings_{timestamp}.json")

    try:
        with open(json_file_path, 'w', encoding='utf-8') as f:
            json.dump(unified_listings, f, ensure_ascii=False, indent=2)
        logger.info(f"Saved unified listings to JSON file: {json_file_path}")
    except Exception as e:
        logger.exception(f"Failed to write listings to JSON file: {e}")

    logger.info("Scraping pipeline finished.")

if __name__ == "__main__":
    run_all_scrapers()
