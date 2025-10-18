from fastapi import FastAPI, Query
from bs4 import BeautifulSoup
import httpx
import pandas as pd
import re
import os
from datetime import datetime

app = FastAPI(title="Shopee Deals API", version="1.0")

CATEGORIES = {
    "top-ofertas": "https://shopee.com.br/flash_sale?category=top_products",
    "moda-feminina": "https://shopee.com.br/flash_sale?category=fashion_women",
    "moda-masculina": "https://shopee.com.br/flash_sale?category=fashion_men",
    "beleza": "https://shopee.com.br/flash_sale?category=beauty",
    "eletronicos": "https://shopee.com.br/flash_sale?category=electronics",
    "computadores": "https://shopee.com.br/flash_sale?category=computers"
}

def extract_price(text):
    try:
        return float(re.sub(r"[^\d,]", "", text).replace(",", "."))
    except:
        return None

async def get_offers(category_url):
    async with httpx.AsyncClient() as client:
        response = await client.get(category_url, timeout=20.0)
        soup = BeautifulSoup(response.text, "html.parser")

    items = []
    for product in soup.select("div.flash-sale-item-card"):
        name = product.select_one("div.flash-sale-item-card__title")
        price_current = product.select_one("div.flash-sale-item-card__price-current")
        price_old = product.select_one("div.flash-sale-item-card__price-old")
        discount = product.select_one("div.flash-sale-item-card__discount")
        image = product.select_one("img")

        if not name or not price_current:
            continue

        name = name.text.strip()
        price_current = extract_price(price_current.text)
        price_old = extract_price(price_old.text) if price_old else None
        discount = discount.text.strip() if discount else None
        image_url = image["src"] if image else None

        if price_old and price_current and price_old > price_current:
            link = "https://shopee.com.br" + (product.find("a")["href"] if product.find("a") else "")
            items.append({
                "nome": name,
                "preco_original": price_old,
                "preco_atual": price_current,
                "desconto": discount,
                "imagem": image_url,
                "link": link
            })
    return items

@app.get("/ofertas")
async def get_ofertas(
    categoria: str = Query("top-ofertas", description="Categoria: top-ofertas, moda-feminina, moda-masculina, beleza, eletronicos, computadores")
):
    categoria = categoria.lower()
    if categoria not in CATEGORIES:
        return {"erro": "Categoria inválida. Use uma das opções: " + ", ".join(CATEGORIES.keys())}

    url = CATEGORIES[categoria]
    items = await get_offers(url)

    if not items:
        return {"mensagem": "Nenhuma oferta encontrada. Tente novamente em outro horário."}

    os.makedirs("data", exist_ok=True)
    df = pd.DataFrame(items)
    filename = f"data/ofertas_{categoria}_{datetime.now().strftime('%Y%m%d_%H%M')}.csv"
    df.to_csv(filename, index=False, encoding="utf-8-sig")

    return {"categoria": categoria, "quantidade": len(items), "ofertas": items}
