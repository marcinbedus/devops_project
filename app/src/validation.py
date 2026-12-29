MAX_NAME_LENGTH = 120
MAX_PRICE = 99_999_999.99


def validate_price(price):
    if isinstance(price, bool) or not isinstance(price, (int, float)):
        return False
    return 0 <= price <= MAX_PRICE


def validate_product(data):
    if not isinstance(data, dict):
        return "Wymagany jest obiekt JSON"

    name = data.get("name")
    if not isinstance(name, str) or not name.strip():
        return "Pole name jest wymagane"
    if len(name.strip()) > MAX_NAME_LENGTH:
        return f"Pole name może mieć najwyżej {MAX_NAME_LENGTH} znaków"

    if not validate_price(data.get("price")):
        return f"Pole price musi być liczbą od 0 do {MAX_PRICE}"

    return None
