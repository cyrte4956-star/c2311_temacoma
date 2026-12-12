import requests

URL = 'https://books.toscrape.com/'

response = requests.get(URL)
print('адреса: ', response.url)
print('код відповіді: ', response.status_code)
print('розмір: ', len(response.text), 'символів')
print('початок html: ')
print(response.text[:120])