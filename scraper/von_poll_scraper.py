from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.chrome.options import Options
import time
import logging

from real_estate_scraper.scraper.base_scraper import BaseScraper
from real_estate_scraper.utils.parsers import extract_property_details
from real_estate_scraper.utils.clean_data import normalize_and_translate

logger = logging.getLogger(__name__)

class VonPollScraper(BaseScraper):
    def __init__(self):
        self.base_url = "https://www.von-poll.com/de/search"
        self.final_data = []

    def fetch_listings(self):
        logger.info("Starting VonPollScraper.")
        chrome_options = Options()
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--window-size=1920,1080")
        driver = webdriver.Chrome(options=chrome_options)

        try:
            driver.get(self.base_url)
            wait = WebDriverWait(driver, 20)

            try:
                logger.debug("Trying to accept cookie consent.")
                cookie_button = wait.until(EC.element_to_be_clickable((By.ID, "CybotCookiebotDialogBodyLevelButtonLevelOptinAllowAll")))
                cookie_button.click()
                logger.debug("Cookie consent accepted.")
            except TimeoutException:
                logger.warning("Cookie consent button not found or timed out.")

            logger.info("Entering search location.")
            location_input = wait.until(EC.element_to_be_clickable((By.ID, "search_input")))
            time.sleep(5)
            location_input.clear()
            location_input.send_keys("Berlin, Germany")
            time.sleep(2)

            find_now_button = wait.until(EC.element_to_be_clickable((By.ID, "button-filter")))
            find_now_button.click()
            logger.info("Search submitted.")

            try:
                logger.debug("Attempting to change results per page to 50.")
                dropdown = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "a.selectBox.form-select.selectBox-dropdown")))
                dropdown.click()
                option_50 = wait.until(EC.element_to_be_clickable((By.XPATH, "//ul[contains(@class, 'selectBox-dropdown-menu')]/li/a[contains(text(), '50 Ergebnisse')]")))
                option_50.click()
                logger.info("Changed results per page to 50.")
                time.sleep(3)
            except Exception:
                logger.warning("Could not change results per page.")

            current_page = 1
            while True:
                logger.info(f"Processing page {current_page}")
                wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".search-result")))
                time.sleep(2)
                results = driver.find_elements(By.CSS_SELECTOR, ".search-result")

                if not results:
                    logger.info("No results found. Ending pagination.")
                    break

                for i, card in enumerate(results):
                    logger.debug(f"Parsing card {i + 1} on page {current_page}")
                    house_data = self._parse_card(card)
                    if house_data.get("Listing URL"):
                        details = extract_property_details(house_data["Listing URL"])
                        house_data.update(details)
                    self.final_data.append(normalize_and_translate(house_data, 'Von Poll'))

                if not self._go_to_next_page(driver, wait):
                    logger.info("No next page button or pagination ended.")
                    break

                current_page += 1
        except Exception as e:
            logger.exception(f"Unexpected error during scraping: {e}")
        finally:
            driver.quit()
            logger.info("Driver session closed.")

        logger.info("Finished scraping.")
        return self.final_data

    def _parse_card(self, card):
        def safe_find(selector, by=By.CSS_SELECTOR, attr="text", default=""):
            try:
                el = card.find_element(by, selector)
                return el.text.strip() if attr == "text" else el.get_attribute(attr)
            except NoSuchElementException:
                return default

        image_url = safe_find("#rslides1_s0 > a > img", attr="src")
        if image_url == '':
            image_url = safe_find("#rslides2_s0 > a > img", attr="src")

        data = {
            "Title": safe_find(".main-title-text"),
            "Price": safe_find(".result-footer .price"),
            "Rooms": safe_find(".property-spec span:nth-of-type(2)"),
            "Living Space": safe_find(".property-spec span:nth-of-type(4)"),
            "Image URL": image_url,
            "Listing URL": safe_find("a.property-link", attr="href"),
            "Address": safe_find("address.address.title-text"),
            "Reference Number": safe_find("span.ref.title-text")
        }
        logger.debug(f"Parsed data: {data}")
        return data

    def _go_to_next_page(self, driver, wait):
        try:
            pager = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "nav.pager__navigation")))
            next_btn = pager.find_element(By.CSS_SELECTOR, "button[rel='next']")
            if next_btn.is_enabled():
                logger.debug("Navigating to next page.")
                next_btn.click()
                time.sleep(5)
                return True
        except Exception:
            logger.debug("Next page button not found or disabled.")
        return False

    def parse_listing_details(self, url):
        logger.debug(f"Extracting property details from {url}")
        return extract_property_details(url)
