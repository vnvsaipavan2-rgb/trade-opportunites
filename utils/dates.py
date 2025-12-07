import datetime

def get_expiry_dates():
    today = datetime.date.today()
    current_month = today.month
    current_year = today.year

    next_month = current_month + 1
    next_month_year = current_year
    if next_month > 12:
        next_month = 1
        next_month_year += 1

    return (current_month, current_year), (next_month, next_month_year)
