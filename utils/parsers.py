import requests
from bs4 import BeautifulSoup

def extract_property_details(listing_url):
    response = requests.get(listing_url)
    if response.status_code != 200:
        print(f"Failed to fetch detail page: {listing_url}")
        return {}

    soup = BeautifulSoup(response.text, 'html.parser')
    details = {}
    rows = soup.select('tbody tr')

    label_translations = {
        'zustand': 'Condition',
        'bodenbelag': 'Flooring',
        'ausstattung': 'Equipment',
        'infrastruktur': 'Infrastructure',
        'modernisierung / sanierung': 'Renovation Year',
        'zustand der immobilie': 'Property Condition',
        'zimmer': 'Rooms',
        'schlafzimmer': 'Bedrooms',
        'badezimmer': 'Bathrooms',
        'baujahr': 'Year Built',
        'stellplatz': 'Parking',
        'energieausweis': 'Energy Certificate',
        'heizungsart': 'Heating Type',
        'befeuerung': 'Fuel Type',
        'kaufpreis': 'Purchase Price',
        'wohnfläche': 'Living Area',
        'haustyp': 'House Type',
        'provision': 'Commission',
        'tel.': 'Phone',
        'e-mail': 'Email',
        'immobilie weiterempfehlen': 'Recommend Property',
        'alle immobilien dieses shops': 'All Properties of This Shop',
        'shop berlin – city-west': 'Shop Berlin – City-West',
        'immobiliendetails drucken': 'Print Property Details',
        'objektnummer': 'Listing ID'
    }

    for row in rows:
        try:
            cols = row.find_all('td')
            if len(cols) == 2:
                label = cols[0].get_text(strip=True).lower()
                value = cols[1].get_text(strip=True)
                label = label_translations.get(label, label.capitalize())
                details[label] = value
        except Exception as e:
            print("Error parsing row in listing detail:", e)

    return details

