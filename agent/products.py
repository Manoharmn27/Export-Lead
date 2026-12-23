"""Product watchlist and shared settings for the agent.

HS codes are 6-digit Harmonized System codes (HS 2022).
Edit PRODUCTS to add or remove products. Keep the same dict shape.
"""

PRODUCTS = [
    # --- Spices and spice-related products ---
    {"hs": "090411", "name": "Black pepper, raw", "category": "Spices"},
    {"hs": "090421", "name": "Chillies, dried (raw)", "category": "Spices"},
    {"hs": "090422", "name": "Chillies, crushed or ground", "category": "Spices"},
    {"hs": "090510", "name": "Vanilla", "category": "Spices"},
    {"hs": "090611", "name": "Cinnamon (Ceylon type), raw", "category": "Spices"},
    {"hs": "090620", "name": "Cinnamon, crushed or ground", "category": "Spices"},
    {"hs": "090710", "name": "Cloves, raw", "category": "Spices"},
    {"hs": "090811", "name": "Nutmeg, raw", "category": "Spices"},
    {"hs": "090921", "name": "Coriander seeds, raw", "category": "Spices"},
    {"hs": "090922", "name": "Coriander, crushed or ground", "category": "Spices"},
    {"hs": "090931", "name": "Cumin seeds, raw", "category": "Spices"},
    {"hs": "090961", "name": "Fennel / anise / caraway seeds", "category": "Spices"},
    {"hs": "091011", "name": "Ginger, raw", "category": "Spices"},
    {"hs": "091012", "name": "Ginger, crushed or ground", "category": "Spices"},
    {"hs": "091020", "name": "Saffron", "category": "Spices"},
    {"hs": "091030", "name": "Turmeric", "category": "Spices"},
    {"hs": "091091", "name": "Spice mixtures (masala / curry blends)", "category": "Spices"},
    {"hs": "091099", "name": "Other spices (fenugreek, etc.)", "category": "Spices"},
    # --- Tea, nuts, herbs, oils, rice ---
    {"hs": "090230", "name": "Black tea, retail packs (<= 3 kg)", "category": "Tea & plantation"},
    {"hs": "090240", "name": "Black tea, bulk", "category": "Tea & plantation"},
    {"hs": "080131", "name": "Cashew nuts, in shell", "category": "Nuts & seeds"},
    {"hs": "080132", "name": "Cashew nuts, shelled", "category": "Nuts & seeds"},
    {"hs": "120740", "name": "Sesame seeds", "category": "Nuts & seeds"},
    {"hs": "121190", "name": "Herbs and plants for pharmacy (incl. psyllium)", "category": "Herbs"},
    {"hs": "330124", "name": "Peppermint essential oil", "category": "Essential oils"},
    {"hs": "330125", "name": "Other mint oils", "category": "Essential oils"},
    {"hs": "100630", "name": "Milled rice (incl. basmati)", "category": "Rice"},
    # --- Indian crafts and textiles ---
    {"hs": "741810", "name": "Copper / brass table and kitchen articles", "category": "Crafts & textiles"},
    {"hs": "711790", "name": "Imitation jewellery", "category": "Crafts & textiles"},
    {"hs": "570110", "name": "Hand-knotted woollen carpets", "category": "Crafts & textiles"},
    {"hs": "630260", "name": "Cotton terry towels", "category": "Crafts & textiles"},
    {"hs": "442199", "name": "Other wooden articles (handicrafts)", "category": "Crafts & textiles"},
    {"hs": "420221", "name": "Leather handbags", "category": "Crafts & textiles"},
]

# Years to compare. Growth is measured from the earliest year with data to the latest.
YEARS = [2023, 2024, 2025]

WORLD = 0        # UN Comtrade partner code for "World"
INDIA = 699      # UN Comtrade partner code for India

PRODUCT_BY_HS = {p["hs"]: p for p in PRODUCTS}
