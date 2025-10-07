from .base_scraper import BaseScraper
from bs4 import BeautifulSoup
import requests
import time
import logging
from real_estate_scraper.utils.parsers import extract_property_details
from real_estate_scraper.utils.clean_data import normalize_and_translate

logger = logging.getLogger(__name__)

class OhneMaklerScraper(BaseScraper):
    def __init__(self, base_url='https://www.ohne-makler.net/immobilien/immobilie-kaufen/berlin/berlin-tempelhof/', pages=15):
        self.base_url = base_url
        self.pages = pages
        self.final_data = []

    def fetch_listings(self):
        logger.info("Starting to fetch listings.")
        for page in range(1, self.pages + 1):
            url = f"{self.base_url}?page={page}"
            logger.info(f"Fetching page {page}: {url}")
            try:
                response = requests.get(url)
                if response.status_code != 200:
                    logger.warning(f"Failed to fetch page {page}, status code: {response.status_code}")
                    continue

                soup = BeautifulSoup(response.text, 'html.parser')
                cards = soup.find_all('div', class_='col-span-12 md:col-span-6 xl:col-span-4 min-h-0')

                if not cards:
                    logger.info(f"No more listings found on page {page}. Stopping.")
                    break

                for i, card in enumerate(cards):
                    logger.debug(f"Parsing card {i + 1} on page {page}")
                    house_data = self._parse_card(card)
                    if house_data.get("Listing URL"):
                        details = self.parse_listing_details(house_data["Listing URL"])
                        house_data.update(details)
                    self.final_data.append(normalize_and_translate(house_data, 'Ohne Makler'))

                time.sleep(1)  # Be polite

            except Exception as e:
                logger.exception(f"Exception while processing page {page}: {e}")

        logger.info("Finished fetching listings.")
        return self.final_data

    def _parse_card(self, card):
        def safe_find(func, default=""):
            try:
                return func().strip()
            except Exception:
                return default

        try:
            title = safe_find(lambda: card.find('h4').get_text())
            price = safe_find(lambda: card.find('span', class_='text-primary-500').get_text())
            location = safe_find(lambda: card.find('div', class_='flex items-center text-slate-800').get_text())
            details_divs = card.find_all('div', class_='flex items-center')
            rooms = safe_find(lambda: details_divs[0].find('span').get_text()) if len(details_divs) > 0 else ""
            living_space = safe_find(lambda: details_divs[1].find('span').get_text()) if len(details_divs) > 1 else ""
            plot_size = safe_find(lambda: details_divs[2].find('span').get_text()) if len(details_divs) > 2 else ""
            image_url = card.find('img')['src'] if card.find('img') else ""
            listing_url = 'https://www.ohne-makler.net' + card.find('a', href=True)['href'] if card.find('a', href=True) else ""

            return {
                "Title": title,
                "Price": price,
                "Location": location,
                "Rooms": rooms,
                "Living Space": living_space,
                "Plot Size": plot_size,
                "Image URL": image_url,
                "Listing URL": listing_url
            }

        except Exception as e:
            logger.exception(f"Error parsing card: {e}")
            return {}

    def parse_listing_details(self, url):
        logger.debug(f"Fetching listing details from: {url}")
        try:
            response = requests.get(url)
            if response.status_code != 200:
                logger.warning(f"Failed to fetch details for URL {url}, status code: {response.status_code}")
                return {}

            soup = BeautifulSoup(response.text, 'html.parser')
            details = {}
            rows = soup.select('tbody tr.empty\\:hidden')

            for row in rows:
                cols = row.find_all('td')
                if len(cols) == 2:
                    label = cols[0].get_text(strip=True).lower()
                    value = cols[1].get_text(strip=True)
                    label_translations = {
                        'zustand': 'Condition',
                        'bodenbelag': 'Floor',
                        'ausstattung': 'Equipment',
                        'infrastruktur': 'Infrastructure'
                    }
                    label = label_translations.get(label, label.capitalize())
                    details[label] = value

            return details

        except Exception as e:
            logger.exception(f"Error parsing listing details from {url}: {e}")
            return {}
