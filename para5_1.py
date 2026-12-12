from urllib.parse import urlparse

parts = urlparse('https://books.toscrape.com/catalogue/category/books_1/page-2.html')
print('протокол: ', parts.scheme)
print('домен: ', parts.netloc)
print('шлях: ', parts.path)