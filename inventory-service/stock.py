import threading
import json
import pathlib

stock_lock = threading.Lock()
_seed_loaded = False
BASE_STOCK = {
    "tshirt-white-m": 1000,
    "jeans-regular-32": 50,
    "wool-scarf-gray": 2,
}
STOCK = {}


def ensure_seed_loaded():
    global _seed_loaded
    if _seed_loaded:
        return

    stock_file = pathlib.Path(__file__).with_name("dummy_stock.json")
    with stock_lock:
        if _seed_loaded:
            return

        STOCK.update(BASE_STOCK)
        loaded = 0
        if not stock_file.exists():
            _seed_loaded = True
            print("dummy stock file not found, loaded base stock only")
            return

        try:
            raw = json.loads(stock_file.read_text(encoding="utf-8"))
            if not isinstance(raw, dict):
                _seed_loaded = True
                print("dummy stock file has invalid format, loaded base stock only")
                return

            for sku, qty in raw.items():
                if not isinstance(sku, str):
                    continue
                try:
                    qty_int = int(qty)
                except (TypeError, ValueError):
                    continue
                if qty_int <= 0:
                    continue
                STOCK[sku] = qty_int
                loaded += 1
            _seed_loaded = True
            print(f"loaded base stock + {loaded} sku entries from dummy_stock.json")
        except Exception as exc:
            _seed_loaded = True
            print(f"failed to load dummy stock, loaded base stock only: {exc}")


def try_reserve(order_payload: dict) -> tuple[bool, str]:
    ensure_seed_loaded()
    order_lines = order_payload.get("items") or []

    with stock_lock:
        for line in order_lines:
            sku = line.get("sku")
            requested_qty = int(line.get("qty", 0))

            if not sku or sku not in STOCK:
                return False, f"unknown_sku:{sku}"

            available = STOCK[sku]
            if available < requested_qty:
                return False, f"insufficient_stock:{sku}"

        for line in order_lines:
            sku = line["sku"]
            requested_qty = int(line["qty"])
            STOCK[sku] -= requested_qty

    return True, ""
