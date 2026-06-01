from pydantic import BaseModel


class OrderItem(BaseModel):
    sku: str
    qty: int
    unit_price: float


class PlaceOrderRequest(BaseModel):
    customer_id: str | None = None
    items: list[OrderItem]
