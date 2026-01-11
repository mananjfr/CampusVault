import random
import string

def generate_password(name, length=10, use_upper=True, use_lower=True, use_numbers=True, use_symbols=True):
    # Character sets
    upper = string.ascii_uppercase
    lower = string.ascii_lowercase
    numbers = string.digits
    symbols = "!@#$%^&*()_+{}[]<>?/|"

    # Build character pool
    chars = ""
    if use_upper: chars += upper
    if use_lower: chars += lower
    if use_numbers: chars += numbers
    if use_symbols: chars += symbols

    if not chars:
        return "Error: No character types selected."

    # Mix name into password
    base = ""
    if name:
        base = ''.join(
            ch.upper() if random.choice([True, False]) else ch.lower()
            for ch in name[:4]
        )

    remaining_length = max(length - len(base), 0)
    random_part = ''.join(random.choice(chars) for _ in range(remaining_length))

    return base + random_part