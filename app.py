from copy import deepcopy
from dataclasses import asdict, dataclass
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

app = FastAPI(title="POC Gestion de Stock FIFO")


@dataclass
class Lot:
    id: int
    product: str
    purchase_price: float
    quantity: int


class AddLotPayload(BaseModel):
    product: str = Field(..., min_length=1)
    purchase_price: float = Field(..., gt=0)
    quantity: int = Field(..., gt=0)


class UpdateLotPayload(BaseModel):
    product: str = Field(..., min_length=1)
    purchase_price: float = Field(..., gt=0)
    quantity: int = Field(..., ge=0)


class SellPayload(BaseModel):
    product: str = Field(..., min_length=1)
    quantity: int = Field(..., gt=0)
    sale_price: float = Field(..., gt=0)


LOTS: list[Lot] = []
LAST_SALE_RESULT: dict | None = None
NEXT_LOT_ID = 1


def normalize_product_name(name: str) -> str:
    return name.strip()


def get_available_quantity(product: str) -> int:
    normalized = normalize_product_name(product).lower()
    return sum(
        lot.quantity
        for lot in LOTS
        if lot.product.lower() == normalized and lot.quantity > 0
    )


def get_lot_or_404(lot_id: int) -> Lot:
    for lot in LOTS:
        if lot.id == lot_id:
            return lot
    raise HTTPException(status_code=404, detail="Lot introuvable.")


def sell_product_fifo(product: str, quantity: int, sale_price: float) -> dict:
    normalized = normalize_product_name(product)
    available_quantity = get_available_quantity(normalized)

    if available_quantity < quantity:
        raise ValueError(
            f"Stock insuffisant pour {normalized}. Disponible: {available_quantity}, demande: {quantity}."
        )

    remaining_to_sell = quantity
    total_cost = 0.0
    calculation_lines: list[str] = []
    consumption_details: list[dict] = []

    for lot in LOTS:
        if remaining_to_sell == 0:
            break

        if lot.product.lower() != normalized.lower() or lot.quantity == 0:
            continue

        consumed_quantity = min(lot.quantity, remaining_to_sell)
        line_cost = consumed_quantity * lot.purchase_price

        total_cost += line_cost
        lot.quantity -= consumed_quantity
        remaining_to_sell -= consumed_quantity

        calculation_lines.append(
            f"({consumed_quantity} x {lot.purchase_price:.2f}) = {line_cost:.2f}"
        )
        consumption_details.append(
            {
                "lot_id": lot.id,
                "consumed_quantity": consumed_quantity,
                "unit_purchase_price": lot.purchase_price,
                "line_cost": line_cost,
            }
        )

    revenue = quantity * sale_price
    margin = revenue - total_cost

    return {
        "product": normalized,
        "quantity_sold": quantity,
        "sale_price": sale_price,
        "total_cost": total_cost,
        "total_revenue": revenue,
        "margin": margin,
        "calculation": " + ".join(calculation_lines),
        "details": consumption_details,
    }


def serialize_lots() -> list[dict]:
    return [asdict(lot) for lot in LOTS]


def serialize_available_products() -> list[dict]:
    products: dict[str, int] = {}

    for lot in LOTS:
        if lot.quantity <= 0:
            continue
        products[lot.product] = products.get(lot.product, 0) + lot.quantity

    return [
        {"product": product, "available_quantity": quantity}
        for product, quantity in sorted(products.items())
    ]


@app.get("/", response_class=HTMLResponse)
def index() -> HTMLResponse:
    html_path = Path(__file__).parent / "templates" / "index.html"
    return HTMLResponse(html_path.read_text(encoding="utf-8"))


@app.get("/api/lots")
def list_lots() -> dict:
    return {
        "lots": serialize_lots(),
        "available_products": serialize_available_products(),
        "last_sale_result": deepcopy(LAST_SALE_RESULT),
    }


@app.post("/api/lots")
def add_lot(payload: AddLotPayload) -> dict:
    global NEXT_LOT_ID

    lot = Lot(
        id=NEXT_LOT_ID,
        product=normalize_product_name(payload.product),
        purchase_price=payload.purchase_price,
        quantity=payload.quantity,
    )
    NEXT_LOT_ID += 1
    LOTS.append(lot)
    return {
        "message": "Lot ajoute avec succes.",
        "lot": asdict(lot),
        "lots": serialize_lots(),
        "available_products": serialize_available_products(),
    }


@app.put("/api/lots/{lot_id}")
def update_lot(lot_id: int, payload: UpdateLotPayload) -> dict:
    lot = get_lot_or_404(lot_id)
    lot.product = normalize_product_name(payload.product)
    lot.purchase_price = payload.purchase_price
    lot.quantity = payload.quantity

    return {
        "message": "Lot modifie avec succes.",
        "lot": asdict(lot),
        "lots": serialize_lots(),
        "available_products": serialize_available_products(),
        "last_sale_result": deepcopy(LAST_SALE_RESULT),
    }


@app.delete("/api/lots/{lot_id}")
def delete_lot(lot_id: int) -> dict:
    lot = get_lot_or_404(lot_id)
    LOTS.remove(lot)

    return {
        "message": "Lot supprime avec succes.",
        "lots": serialize_lots(),
        "available_products": serialize_available_products(),
        "last_sale_result": deepcopy(LAST_SALE_RESULT),
    }


@app.post("/api/sell")
def sell_product(payload: SellPayload) -> dict:
    global LAST_SALE_RESULT

    try:
        LAST_SALE_RESULT = sell_product_fifo(
            product=payload.product,
            quantity=payload.quantity,
            sale_price=payload.sale_price,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {
        "message": "Vente enregistree avec succes.",
        "sale_result": LAST_SALE_RESULT,
        "lots": serialize_lots(),
        "available_products": serialize_available_products(),
    }
