from kiteconnect import KiteConnect
from config import settings

class KiteService:
    def __init__(self):
        self.kite = KiteConnect(api_key=settings.API_KEY)
        self.kite.set_access_token(settings.ACCESS_TOKEN)

    def get_profile(self):
        return self.kite.profile()

    def get_instruments(self, exchange="NFO", tradingsymbol=None):
        instruments = self.kite.instruments(exchange)
        if tradingsymbol:
            return [inst for inst in instruments if inst['tradingsymbol'] == tradingsymbol]
        return instruments

    def get_quotes(self, instruments):
        return self.kite.quote(instruments)
