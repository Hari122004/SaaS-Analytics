def format_currency(amount: float) -> str:
    return f"${amount:,.2f}" if amount is not None else "$0.00"


def format_percentage(value: float) -> str:
    return f"{value:.2f}%" if value is not None else "0.00%"
