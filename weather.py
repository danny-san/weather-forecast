from datetime import datetime
import re
from urllib.request import urlopen

import geocoder
import requests


BASE_URL = 'https://api.open-meteo.com/v1/forecast?'
DEGREE = '°C'


class Locator:
    """Класс локатора для определения координат и населенного пункта юзера."""

    def __init__(self) -> None:
        self._ip = self.__find_ip()
        self._geolocation = geocoder.ip(self._ip)

    def __find_ip(self) -> str | None:
        """Метод определения внешнего IP-адреса пользователя."""
        try:
            d = str(urlopen('http://checkip.dyndns.com/').read())
        except Exception as e:
            print(e)
            raise ConnectionError('Please check your internet connection.')
        else:
            return re.compile(
                r'Address: (\d+\.\d+\.\d+\.\d+)'
            ).search(d).group(1)

    def get_location(self) -> str:
        """Метод возврата населенного пункта пользователя."""
        return self._geolocation.city

    def get_latitude(self) -> float:
        """Метод возврата географической широты населенного пункта."""
        return self._geolocation.latlng[0]

    def get_longitude(self) -> float:
        """Метод возврата географической долготы населенного пункта."""
        return self._geolocation.latlng[1]


class Forecast:
    """Класс прогноза погоды."""

    def __init__(self, locator: Locator) -> None:
        self._latitude = locator.get_latitude()
        self._longitude = locator.get_longitude()
        self._city = locator.get_location()
        self._start_url = (
            f'{BASE_URL}latitude={self._latitude}&longitude={self._longitude}'
            '&daily=temperature_2m_max,temperature_2m_min,precipitation_'
            'probability_max&timezone=auto'
        )

    def show_weather_today(self) -> None:
        """Метод вывода прогноза на сегодня."""
        url = (
            self._start_url + '&forecast_days=1'
        )
        response = requests.get(url)
        data = response.json()
        temp_min = data['daily']['temperature_2m_min'][0]
        temp_max = data['daily']['temperature_2m_max'][0]
        precipitation = data['daily']['precipitation_probability_max'][0]
        print(
            f'Today in {self._city}: t° from {temp_min} to '
            f'{temp_max} {DEGREE}, precipitation probability up to '
            f'{precipitation}%.'
        )

    def show_weather_for_week(self) -> None:
        """Метод вывода прогноза на неделю."""
        response = requests.get(self._start_url)
        data = response.json()
        date_format = '%Y-%m-%d'
        print('\tDay\t\t\tt °C\t\tPrecipitation %, up to')
        for i in range(7):
            date = data['daily']['time'][i]
            date_parsed = datetime.strptime(date, date_format)
            date_visible = date_parsed.strftime('%B %d, %A')
            temp_min = data['daily']['temperature_2m_min'][i]
            temp_max = data['daily']['temperature_2m_max'][i]
            precipitation = data['daily']['precipitation_probability_max'][i]
            print(
                f'{date_visible}:\t\t{temp_min} — '
                f'{temp_max}\t\t{precipitation}%'
            )


def main() -> None:
    print('Getting your location...')
    locator = Locator()
    forecast = Forecast(locator)
    forecast.show_weather_today()
    forecast.show_weather_for_week()


if __name__ == '__main__':
    main()
