import re


def normalize_indian_phone(number):
    """
    Normalize Indian mobile numbers to a 10-digit format.

    Accepted examples:
      +91 9876543210 -> 9876543210
      91-9876543210  -> 9876543210
      09876543210    -> 9876543210
      98765 43210    -> 9876543210

    Returns an empty string for invalid or missing numbers.
    """
    if number is None:
        return ""

    value = str(number).strip()
    if not value:
        return ""

    # Remove common spreadsheet float suffix without changing valid digits.
    if re.fullmatch(r"\d+\.0", value):
        value = value[:-2]

    digits = re.sub(r"\D", "", value)

    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    elif len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]

    if len(digits) == 10 and digits[0] in "6789":
        return digits

    return ""
