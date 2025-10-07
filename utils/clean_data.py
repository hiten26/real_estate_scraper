import re
import csv

# Translation map: German -> English
TRANSLATION_MAP = {
    # Common/Meta
    "Title": "title",
    "Price": "price_eur",
    "Kaufpreis": "price_eur",
    "Location": "location",
    "Address": "location",
    "Listing URL": "listing_url",
    "Image URL": "image_url",
    "Objektart": "property_type",
    "Objekttyp": "property_subtype",
    "Aktuelle nutzung": "current_use",
    "Übernahme ab": "available_from",
    "Kaufnebenkosten": "purchase_fees",
    "Gesamtkosten": "total_price",
    "Hausgeld mtl.": "monthly_maintenance",
    "Condition": "condition",
    "Property Condition": "condition",
    "Bauweise": "construction_type",
    "Anzahl etagen": "total_floors",
    "Stockwerk": "floor",
    "Etage": "floor",
    "Wohnungstyp": "property_subtype",
    "Living Space": "living_area_m2",
    "Living Area": "living_area_m2",
    "Plot Size": "plot_size",
    "Baujahr": "year_built",
    "Year Built": "year_built",
    "Baujahr laut energieausweis": "year_built",
    "Rooms": "rooms",
    "Bedrooms": "bedrooms",
    "Schlafzimmer (anzahl)": "bedrooms",
    "Bathrooms": "bathrooms",
    "Badezimmer (anzahl)": "bathrooms",
    "Fußboden": "flooring",
    "Heizung": "heating",
    "Heating Type": "heating",
    "Wesentlicher energieträger": "fuel_type",
    "Fuel Type": "fuel_type",
    "Energieausweistyp": "energy_certificate_type",
    "Energy Certificate": "energy_certificate_type",
    "Energieverbrauchskennwert": "energy_consumption",
    "Endenergiebedarf": "energy_consumption",
    "Energie-effizienzklasse": "energy_class",
    "Energieausweis gültig bis": "energy_cert_valid_until",
    "Equipment": "equipment",
    "Balkon-/terrassenfläche": "balcony_area",
    "Infrastructure": "infrastructure",
    "Commission": "commission",
    "Listing ID": "external_id",
    "Reference Number": "external_id",
    "Objekt-nr": "external_id",
    "Phone": "phone",
    "Email": "email",
}

def parse_price(price_str):
    if not price_str or not re.search(r'\d', price_str):
        return None
    try:
        # Remove non-numeric and non-decimal characters (handle € and thousands separators)
        numeric_str = re.sub(r'[^\d,]', '', price_str).replace(',', '.')
        return float(numeric_str)
    except ValueError:
        return None

def parse_area(area_str):
    if not area_str or not isinstance(area_str, str):
        return None
    # Match numbers with optional commas or periods, ignore standalone periods
    match = re.search(r'\d[\d.,]*', area_str)
    if not match:
        return None
    num_str = match.group().replace(',', '.')
    try:
        return float(num_str)
    except ValueError:
        return None

def normalize_and_translate(data, source):
    result = {}
    for key, value in data.items():
        if key == 'Image URL':
            translated_key = 'image_url'
            clean_value = value
            result[translated_key] = clean_value
            continue

        clean_key = key.strip()
        clean_value = value.strip() if isinstance(value, str) else value

        # Translate key if possible
        translated_key = TRANSLATION_MAP.get(clean_key, clean_key)

        # Normalize specific fields
        if translated_key == "price_eur":
            clean_value = parse_price(clean_value)
        elif translated_key in {"living_area_m2", "balcony_area", "energy_consumption"}:
            clean_value = parse_area(clean_value)
        elif translated_key in {"rooms", "bedrooms", "bathrooms", "total_floors", "year_built"}:
            try:
                clean_value = int(float(clean_value))
            except (TypeError, ValueError):
                clean_value = None

        result[translated_key] = clean_value

    result["source"] = source
    return result

def get_all_fields(datasets):
    keys = set()
    for dataset in datasets:
        for d in dataset:
            keys.update(d.keys())
    return sorted(keys)

