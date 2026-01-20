from decimal import Decimal

def convert_floats_to_decimal(value):
    """
    Recursively convert all float values to Decimal
    for DynamoDB compatibility.
    """
    if isinstance(value, float):
        return Decimal(str(value))

    if isinstance(value, dict):
        return {k: convert_floats_to_decimal(v) for k, v in value.items()}

    if isinstance(value, list):
        return [convert_floats_to_decimal(v) for v in value]

    return value
