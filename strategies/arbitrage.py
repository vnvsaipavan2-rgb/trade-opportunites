from services.kite import KiteService
from utils.dates import get_expiry_dates

def calculate_calendar_spread():
    """
    Calculates the arbitrage opportunities between current and future month futures.
    """
    kite_service = KiteService()
    instruments = kite_service.get_instruments("NFO")

    (current_month, current_year), (next_month, next_month_year) = get_expiry_dates()

    current_month_futures = {
        inst['tradingsymbol']: inst for inst in instruments
        if inst['instrument_type'] == 'FUT'
        and inst['expiry'].month == current_month
        and inst['expiry'].year == current_year
    }

    next_month_futures = {
        inst['tradingsymbol'].replace(str(current_month), str(next_month)): inst for inst in instruments
        if inst['instrument_type'] == 'FUT'
        and inst['expiry'].month == next_month
        and inst['expiry'].year == next_month_year
    }

    arbitrage_opportunities = []

    for symbol, current_future in current_month_futures.items():
        if symbol in next_month_futures:
            next_future = next_month_futures[symbol]

            quotes = kite_service.get_quotes([current_future['instrument_token'], next_future['instrument_token']])
            
            current_price = quotes[str(current_future['instrument_token'])]['last_price']
            next_price = quotes[str(next_future['instrument_token'])]['last_price']

            if current_price > 0 and next_price > 0:
                percentage_diff = ((next_price - current_price) / current_price) * 100
                arbitrage_opportunities.append({
                    'symbol': symbol,
                    'current_price': current_price,
                    'next_price': next_price,
                    'percentage_diff': percentage_diff
                })

    arbitrage_opportunities.sort(key=lambda x: x['percentage_diff'], reverse=True)

    return arbitrage_opportunities[:10]

def calculate_cash_future_arbitrage():
    """
    Calculates the arbitrage opportunities between cash and future prices.
    """
    kite_service = KiteService()
    nfo_instruments = kite_service.get_instruments("NFO")
    
    (current_month, current_year), _ = get_expiry_dates()

    current_month_futures = [
        inst for inst in nfo_instruments
        if inst['instrument_type'] == 'FUT'
        and inst['expiry'].month == current_month
        and inst['expiry'].year == current_year
    ]

    arbitrage_opportunities = []

    for future in current_month_futures:
        stock_instruments = kite_service.get_instruments(exchange='NSE', tradingsymbol=future['name'])
        
        if stock_instruments:
            stock_instrument = stock_instruments[0]
            quotes = kite_service.get_quotes([stock_instrument['instrument_token'], future['instrument_token']])

            stock_price = quotes[str(stock_instrument['instrument_token'])]['last_price']
            future_price = quotes[str(future['instrument_token'])]['last_price']

            if stock_price > 0 and future_price > 0:
                percentage_diff = ((future_price - stock_price) / stock_price) * 100
                arbitrage_opportunities.append({
                    'symbol': future['name'],
                    'stock_price': stock_price,
                    'future_price': future_price,
                    'percentage_diff': percentage_diff
                })

    arbitrage_opportunities.sort(key=lambda x: x['percentage_diff'], reverse=True)

    return arbitrage_opportunities[:10]
