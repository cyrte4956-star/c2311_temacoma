import sqlite3

conn = sqlite3.connect('deals.db')
cur = conn.cursor()

cur.execute('SELECT COUNT(*), SUM(price) FROM products WHERE rating = 5.0')
count, total_price = cur.fetchone()

print(f'кількість товарів на 5 зірок: {count}')
print(f'загальна ціна: £{total_price:.2f}')

conn.close()
