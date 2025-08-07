import re
from urllib.request import urlopen

import geocoder
import requests


BASE_URL = 'https://api.open-meteo.com/v1/forecast?'


class Locator:

    def __init__(self):
        self._ip = self._find_ip()

    def _find_ip(self):
        try:
            d = str(urlopen('http://checkip.dyndns.com/').read())
        except Exception as e:
            print(e)
            raise ConnectionError('Please check your internet connection.')
        else:
            return re.compile(r'Address: (\d+\.\d+\.\d+\.\d+)').search(d).group(1)

    def _get_location(self):
        return geocoder.ip(self._ip).city


locator = Locator()
print(locator._get_location())
