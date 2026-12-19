import requests
from bs4 import BeautifulSoup
from collections import Counter
from statistics import mean
from urllib.parse import urljoin

RATINGS = {'One': 1,'Two': 2,'Three': 3,'Four': 4,'Five': 5}

CATEGORIES = {'Mystery': 'https://books.toscrape.com/catalogue/category/books/mystery_3/index.html','Classics': 'https://books.toscrape.com/catalogue/category/books/classics_6/index.html'}


def clean_price(text):
    return float(text.strip().replace('£', ''))


def scrape_page(url):
    books = []

    while url:
        response = requests.get(url)
        response.raise_for_status()
        response.encoding = 'utf-8'

        soup = BeautifulSoup(response.text, 'html.parser')

        for card in soup.select('article.product_pod'):
            books.append({
                'title': card.h3.a['title'],
                'price': clean_price(
                    card.select_one('p.price_color').get_text()
                ),
                'rating': RATINGS[
                    card.select_one('p.star-rating')['class'][1]
                ]
            })

        next_page = soup.select_one('li.next a')

        if next_page:
            url = urljoin(url, next_page['href'])
        else:
            url = None

    return books



def show_statistics(category, books):
    prices = [book['price'] for book in books]

    cheapest = min(books, key=lambda b: b['price'])
    most_expensive = max(books, key=lambda b: b['price'])

    ratings = Counter(book['rating'] for book in books)

    print('\nкатегория:', category.lower())
    print('всього книжок:', len(books))
    print(f'середня ціна: £{mean(prices):.2f}')

    print('найдешевша книжка:', cheapest['title'].lower(), f"£{cheapest['price']:.2f}")
    print('найдорожча книжка:', most_expensive['title'].lower(), f"£{most_expensive['price']:.2f}")

    print('\nкількість книжок за рейтингом:')

    for rating in range(1, 6):
        print(f'{rating} зірок: {ratings.get(rating, 0)}')



def main():
    for category, url in CATEGORIES.items():
        print(f'\nкнижки: {category}')
        books = scrape_page(url)
        show_statistics(category, books)


if __name__ == '__main__':
    main()
