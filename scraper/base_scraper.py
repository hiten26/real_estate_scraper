from abc import ABC, abstractmethod

class BaseScraper(ABC):
    @abstractmethod
    def fetch_listings(self):
        pass

    @abstractmethod
    def parse_listing_details(self, url):
        pass
