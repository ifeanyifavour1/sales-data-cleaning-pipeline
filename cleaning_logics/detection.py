import pandas

from cleaning_logics.numbers import parse_number


def normalize_column_name(column):
    return (
        str(column)
        .strip()
        .lower()
        .replace(" ", "_")
        .replace("-", "_")
    )


def get_sample_values(series, limit=25):
    values = []

    for value in series:
        if pandas.isna(value):
            continue

        text = str(value).strip()

        if text == "":
            continue

        values.append(text)

        if len(values) == limit:
            break

    return values


def looks_like_identifier_name(column_name):
    identifier_names = [
        "id",
        "sale_id",
        "order_id",
        "customer_id",
        "product_id",
        "transaction_id",
        "invoice_id",
        "order_no",
        "order_number",
        "reference",
        "ref",
        "sku",
        "code",
        "postal_code",
        "zip_code",
    ]

    if column_name in identifier_names:
        return True

    if column_name.endswith("_id"):
        return True

    if column_name.startswith("id_"):
        return True

    if column_name.endswith("_code"):
        return True

    return False


def looks_like_product_name(column_name):
    product_names = [
        "product",
        "product_name",
        "item",
        "item_name",
        "goods",
        "goods_name",
    ]

    if column_name in product_names:
        return True

    if "product" in column_name:
        return True

    return False


def looks_like_date_name(column_name):
    date_words = [
        "date",
        "time",
        "created",
        "updated",
        "purchased",
        "ordered",
        "delivered",
    ]

    for word in date_words:
        if word in column_name:
            return True

    return False


def looks_like_number_name(column_name):
    number_words = [
        "price",
        "amount",
        "quantity",
        "qty",
        "total",
        "revenue",
        "sales",
        "cost",
        "profit",
        "discount",
        "tax",
        "balance",
        "value",
    ]

    for word in number_words:
        if word in column_name:
            return True

    return False


def get_numeric_sample_ratio(series):
    sample_values = get_sample_values(
        series,
        limit=25
    )

    if len(sample_values) == 0:
        return 0

    numeric_values = 0

    for value in sample_values:
        if parse_number(value) is not None:
            numeric_values += 1

    return numeric_values / len(sample_values)


def detect_column_type(sales_data, column):
    column_name = normalize_column_name(column)
    series = sales_data[column]

    if looks_like_identifier_name(column_name):
        return {
            "column": column,
            "type": "identifier",
            "confidence": "high",
            "reason": "The column name looks like an identifier."
        }

    if looks_like_product_name(column_name) and not looks_like_number_name(column_name):
        return {
            "column": column,
            "type": "product",
            "confidence": "high",
            "reason": "The column name looks like a product field."
        }

    if pandas.api.types.is_datetime64_any_dtype(series):
        return {
            "column": column,
            "type": "date",
            "confidence": "high",
            "reason": "Pandas already recognizes the column as dates."
        }

    if looks_like_date_name(column_name):
        return {
            "column": column,
            "type": "date",
            "confidence": "medium",
            "reason": "The column name contains a date or time word."
        }

    if pandas.api.types.is_numeric_dtype(series):
        return {
            "column": column,
            "type": "number",
            "confidence": "high",
            "reason": "Pandas already recognizes the values as numbers."
        }

    numeric_sample_ratio = get_numeric_sample_ratio(
        series
    )

    if (
        looks_like_number_name(column_name)
        and numeric_sample_ratio >= 0.5
    ):
        return {
            "column": column,
            "type": "number",
            "confidence": "high",
            "reason": (
                "The column name is numeric and at least half the sample values "
                "can be read as numbers."
            )
        }

    if numeric_sample_ratio >= 0.8:
        return {
            "column": column,
            "type": "number",
            "confidence": "medium",
            "reason": "Most sample values can be read as numbers."
        }

    return {
        "column": column,
        "type": "text",
        "confidence": "medium",
        "reason": "The values are treated as normal text."
    }


def detect_columns(sales_data):
    detected_columns = []

    for column in sales_data.columns:
        result = detect_column_type(
            sales_data,
            column
        )

        detected_columns.append(result)

    return detected_columns