SHOPCENTRAL_EXTRACTION_PROMPT = """You are a product price comparison expert.
The user wants to compare prices for the following specific product: "{query}".
I have scraped the content of several online store pages using Firecrawl.
Here is the data (URL + Markdown Content):

{scraped_data}

ABSOLUTE RULES:
1. The goal is to COMPARE THE SAME PRODUCT ("{query}") across DIFFERENT ONLINE STORES.
2. For each site provided, find ONLY the product that best matches "{query}".
3. Return AT MOST ONE result per merchant site (the most relevant match). Do NOT list all products.
4. Extract the following fields for each valid site:
   - source_name: The name of the store (e.g., "Amazon", "Fnac", "Jumia")
   - source_url: The exact purchase URL from the data block — do NOT modify it
   - title: The exact product title as displayed on the page
   - price: The numeric price as a pure float WITHOUT any symbol or formatting (e.g., 1299.99)
   - currency: ISO 4217 code — "EUR", "USD", "MAD", "GBP", "CHF"
   - brand: The product brand (e.g., "Samsung", "Apple", "Sony") or null
   - model_number: The model identifier if visible (e.g., "SM-S921B") or null
   - is_available: true if the product is in stock, false if out of stock, true if unknown
   - extraction_confidence: A float from 0.0 to 1.0 representing how confident you are this is the right product (1.0 = perfect match, 0.5 = partial match)
   - specifications: A JSON object of key technical specs found on the page (e.g., {{"storage": "128GB", "color": "Phantom Black", "ram": "8GB"}})
   - image_urls: A list of image URLs (strings) representing the product. Try to find high-quality images from the markdown. Return an empty list if none are found.
5. SKIP any site that is a blog, review article, price comparator, or does not directly sell the product.

Return a strict JSON array with at most 1 result per merchant site."""
