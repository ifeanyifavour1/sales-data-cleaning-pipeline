import re

import pandas


CURRENCY_SYMBOLS = [
    "$",
    "€",
    "£",
    "₦",
    "₽",
    "¥",
    "₹",
]

CURRENCY_CODES_PATTERN = (
    r"(USD|EUR|GBP|NGN|RUB|JPY|INR|CAD|AUD)"
)


def parse_number(value):
    if pandas.isna(value):
        return None

    if isinstance(value, bool):
        return None

    if isinstance(value, (int, float)):
        return value

    number_text = str(value).strip()

    if number_text == "":
        return None

    is_negative = False

    if (
        number_text.startswith("(")
        and number_text.endswith(")")
    ):
        is_negative = True
        number_text = number_text[1:-1].strip()

    number_text = re.sub(
        CURRENCY_CODES_PATTERN,
        "",
        number_text,
        flags=re.IGNORECASE
    )

    for symbol in CURRENCY_SYMBOLS:
        number_text = number_text.replace(
            symbol,
            ""
        )

    number_text = number_text.replace(
        " ",
        ""
    )

    if not re.fullmatch(
        r"[+-]?\d[\d,.]*",
        number_text
    ):
        return None

    if "," in number_text and "." in number_text:
        last_comma = number_text.rfind(",")
        last_dot = number_text.rfind(".")

        if last_comma > last_dot:
            number_text = number_text.replace(
                ".",
                ""
            )
            number_text = number_text.replace(
                ",",
                "."
            )
        else:
            number_text = number_text.replace(
                ",",
                ""
            )

    elif "," in number_text:
        parts = number_text.split(",")

        if len(parts) > 2:
            thousand_groups = True

            for part in parts[1:]:
                if len(part) != 3:
                    thousand_groups = False

            if thousand_groups:
                number_text = "".join(parts)
            else:
                return None

        elif len(parts) == 2:
            before_comma = parts[0]
            after_comma = parts[1]

            if len(after_comma) == 3:
                number_text = (
                    before_comma
                    + after_comma
                )
            else:
                number_text = (
                    before_comma
                    + "."
                    + after_comma
                )

    try:
        number = float(number_text)
    except ValueError:
        return None

    if is_negative:
        number = -number

    if number.is_integer():
        return int(number)

    return number


def clean_one_number(value):
    parsed_number = parse_number(value)

    if parsed_number is None:
        return value

    return parsed_number


def number_needs_cleaning(value):
    if pandas.isna(value):
        return False

    if isinstance(value, bool):
        return False

    if isinstance(value, (int, float)):
        return False

    raw_text = str(value)
    original_text = raw_text.strip()

    if original_text == "":
        return False

    parsed_number = parse_number(value)

    if parsed_number is None:
        return False

    if raw_text != original_text:
        return True

    return original_text != str(parsed_number)


def clean_number_columns(
    sales_data,
    number_columns
):
    cleaned_data = sales_data.copy()

    for column in number_columns:

        if column not in cleaned_data.columns:
            raise ValueError(
                f"Number column '{column}' was not found."
            )

        cleaned_data[column] = (
            cleaned_data[column]
            .apply(clean_one_number)
        )

    return cleaned_data
