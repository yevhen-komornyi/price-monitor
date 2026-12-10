def calculate_price_change(previous_price, current_price):
    if previous_price == 0:
        return None
    
    difference = current_price - previous_price
    percent = (difference / previous_price)*100
    return percent