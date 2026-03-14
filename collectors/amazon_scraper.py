"""Amazon BSR 数据采集（简化版 MVP）"""
import time
import random
import requests
from bs4 import BeautifulSoup
from config import AMAZON_REQUEST_INTERVAL_MIN, AMAZON_REQUEST_INTERVAL_MAX

HEADERS_LIST = [
    {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9",
    },
    {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9",
    },
]


def _random_delay():
    time.sleep(random.uniform(AMAZON_REQUEST_INTERVAL_MIN, AMAZON_REQUEST_INTERVAL_MAX))


def _get_headers():
    return random.choice(HEADERS_LIST)


def search_amazon(keyword, max_pages=1):
    """
    搜索 Amazon 并提取基础商品信息
    返回: list of dict
    """
    products = []
    for page in range(1, max_pages + 1):
        url = f"https://www.amazon.com/s?k={keyword.replace(' ', '+')}&page={page}"
        try:
            _random_delay()
            resp = requests.get(url, headers=_get_headers(), timeout=15)
            if resp.status_code != 200:
                continue
            soup = BeautifulSoup(resp.text, "html.parser")
            items = soup.select('[data-component-type="s-search-result"]')
            for item in items:
                product = _parse_search_item(item, keyword)
                if product:
                    products.append(product)
        except Exception as e:
            print(f"[Amazon] 采集失败 page={page}: {e}")
    return products


def _parse_search_item(item, keyword):
    """解析搜索结果中的单个商品"""
    try:
        title_el = item.select_one("h2 a span")
        title = title_el.text.strip() if title_el else ""

        price_el = item.select_one(".a-price .a-offscreen")
        price = 0.0
        if price_el:
            price_text = price_el.text.replace("$", "").replace(",", "").strip()
            try:
                price = float(price_text)
            except ValueError:
                pass

        rating_el = item.select_one(".a-icon-alt")
        rating = 0.0
        if rating_el:
            try:
                rating = float(rating_el.text.split(" ")[0])
            except (ValueError, IndexError):
                pass

        review_el = item.select_one('[aria-label*="stars"] + span a span')
        review_count = 0
        if review_el:
            try:
                review_count = int(review_el.text.replace(",", "").strip())
            except ValueError:
                pass

        if not title:
            return None

        return {
            "keyword": keyword,
            "title": title,
            "price": price,
            "rating": rating,
            "review_count": review_count,
        }
    except Exception:
        return None


def get_category_stats(keyword):
    """
    获取品类的竞争统计数据
    返回: dict with avg_price, avg_rating, avg_reviews, seller_count
    """
    products = search_amazon(keyword, max_pages=2)
    if not products:
        return {
            "avg_price": 0, "avg_rating": 0, "avg_reviews": 0,
            "seller_count": 0, "products": [],
        }

    prices = [p["price"] for p in products if p["price"] > 0]
    ratings = [p["rating"] for p in products if p["rating"] > 0]
    reviews = [p["review_count"] for p in products if p["review_count"] > 0]

    return {
        "avg_price": round(sum(prices) / len(prices), 2) if prices else 0,
        "avg_rating": round(sum(ratings) / len(ratings), 2) if ratings else 0,
        "avg_reviews": int(sum(reviews) / len(reviews)) if reviews else 0,
        "seller_count": len(products),
        "products": products,
    }
