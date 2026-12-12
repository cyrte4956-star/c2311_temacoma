raw_price = ['£51.77', '£53.74', '£50.10']

def  clean_price(text):
    return float(text.strip().replace('£', ''))

prices = [clean_price(p) for p in raw_price]
print('сума: ', round(sum(prices), 2))
print('найдешевша: ', min(prices))