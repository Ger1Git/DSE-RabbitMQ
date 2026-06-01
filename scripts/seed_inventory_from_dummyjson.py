from __future__ import annotations

import json
import pathlib
import urllib.request

DUMMYJSON_URL = "https://dummyjson.com/products?limit=200"
OUTPUT_PATH = pathlib.Path(__file__).resolve().parents[1] / "inventory-service" / "dummy_stock.json"


def normalize_sku(value: str) -> str:
    sku = "".join(ch.lower() if ch.isalnum() else "-" for ch in value.strip())
    while "--" in sku:
        sku = sku.replace("--", "-")
    return sku.strip("-")


def build_stock_map(products: list[dict]) -> dict[str, int]:
    stock: dict[str, int] = {}
    for product in products:
        pid = product.get("id")
        title = str(product.get("title") or f"product-{pid}")
        source_sku = str(product.get("sku") or title)
        sku = normalize_sku(source_sku)
        qty = int(product.get("stock") or 0)

        # Keep only useful entries and prevent empty/duplicate keys.
        if not sku:
            continue
        if qty <= 0:
            qty = 10
        stock[sku] = max(stock.get(sku, 0), qty)
    return stock


def main() -> None:
    request = urllib.request.Request(
        DUMMYJSON_URL,
        headers={"User-Agent": "Mozilla/5.0"},
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        payload = json.loads(response.read().decode("utf-8"))

    products = payload.get("products") or []
    stock = build_stock_map(products)

    OUTPUT_PATH.write_text(
        json.dumps(stock, indent=2, sort_keys=True),
        encoding="utf-8",
    )

    print(f"Generated {len(stock)} SKUs -> {OUTPUT_PATH}")
    sample = list(stock.items())[:5]
    if sample:
        print("Sample:")
        for sku, qty in sample:
            print(f"  {sku}: {qty}")


if __name__ == "__main__":
    main()
