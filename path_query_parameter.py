import asyncio
from typing import Any, Literal, Union

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator

class Item(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: Union[str, None] = None
    price: float = Field(ge=0)
    tax: Union[float, None] = Field(default=None, ge=0)

    @field_validator("name")
    @classmethod
    def _strip_name(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("name cannot be blank")
        return v


class ItemWithTax(Item):
    price_with_tax: Union[float, None] = None


class ItemPatch(BaseModel):
    name: Union[str, None] = Field(default=None, min_length=1, max_length=100)
    description: Union[str, None] = None
    price: Union[float, None] = Field(default=None, ge=0)
    tax: Union[float, None] = Field(default=None, ge=0)

    @field_validator("name")
    @classmethod
    def _strip_name(cls, v: Union[str, None]) -> Union[str, None]:
        if v is None:
            return v
        v = v.strip()
        if not v:
            raise ValueError("name cannot be blank")
        return v


def _with_tax(item: Item) -> ItemWithTax:
    price_with_tax = None
    if item.tax is not None:
        price_with_tax = item.price + item.tax
    return ItemWithTax(
        name=item.name,
        description=item.description,
        price=item.price,
        tax=item.tax,
        price_with_tax=price_with_tax,
    )


ITEMS: dict[int, ItemWithTax] = {
    1: ItemWithTax(
        name="Apple",
        description="Fresh apple",
        price=10.0,
        tax=1.0,
        price_with_tax=11.0,
    ),
    2: ItemWithTax(
        name="Banana",
        description="Sweet banana",
        price=8.0,
        tax=0.5,
        price_with_tax=8.5,
    ),
}
NEXT_ID = 3
ITEMS_LOCK = asyncio.Lock()


class ErrorDetail(BaseModel):
    code: str
    message: str
    details: Any | None = None


class ErrorEnvelope(BaseModel):
    status: Literal["error"] = "error"
    error: ErrorDetail


class GetItemData(BaseModel):
    item_id: int
    q: Union[str, None] = None
    matched: bool = True
    item: ItemWithTax


class CreateItemData(BaseModel):
    item_id: int
    item: ItemWithTax

class UpdateItemData(BaseModel):
    item_id: int
    updated_data: ItemWithTax
    status: Literal["pending", "confirmed"]

class ListItemsData(BaseModel):
    q: Union[str, None] = None
    offset: int
    limit: int
    total: int
    items: list[GetItemData]

class SuccessEnvelope(BaseModel):
    status: Literal["success"] = "success"
    data: Any


class GetItemResponse(SuccessEnvelope):
    data: GetItemData


class CreateItemResponse(SuccessEnvelope):
    data: CreateItemData


class UpdateItemResponse(SuccessEnvelope):
    data: UpdateItemData

class ListItemsResponse(SuccessEnvelope):
    data: ListItemsData


app = FastAPI()


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorEnvelope(
            error=ErrorDetail(code="http_error", message=str(exc.detail)),
        ).model_dump(),
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content=ErrorEnvelope(
            error=ErrorDetail(
                code="validation_error",
                message="Request validation failed",
                details=exc.errors(),
            ),
        ).model_dump(),
    )


@app.get(
    "/items/{item_id}",
    response_model=GetItemResponse,
)
async def get_item(item_id: int, q: Union[str, None] = None):
    """
    根據 item_id 查詢單一物品。
    可選的查詢參數 q 供自訂篩選或搜尋用途。
    錯誤處理：如果 item_id 不正確會返回 404 錯誤訊息。
    """
    item = ITEMS.get(item_id)
    if not item:
        raise HTTPException(status_code=404, detail=f"Item with id {item_id} not found.")
    matched = True
    if q and q.lower() not in item.name.lower():
        matched = False
    return {
        "status": "success",
        "data": {
            "item_id": item_id,
            "q": q,
            "matched": matched,
            "item": item.model_dump(),
        },
    }

@app.get(
    "/items/",
    response_model=ListItemsResponse,
)
async def list_items(
    q: Union[str, None] = None,
    offset: int = 0,
    limit: int = 50,
):
    if offset < 0:
        raise HTTPException(status_code=400, detail="offset must be >= 0")
    if limit < 1 or limit > 200:
        raise HTTPException(status_code=400, detail="limit must be between 1 and 200")

    items: list[tuple[int, ItemWithTax]] = sorted(ITEMS.items(), key=lambda kv: kv[0])
    if q:
        q_l = q.lower()
        items = [(item_id, item) for item_id, item in items if q_l in item.name.lower()]

    total = len(items)
    page = items[offset : offset + limit]
    results = [
        {"item_id": item_id, "q": q, "matched": True, "item": item.model_dump()}
        for item_id, item in page
    ]
    return {
        "status": "success",
        "data": {
            "q": q,
            "offset": offset,
            "limit": limit,
            "total": total,
            "items": results,
        },
    }

@app.post(
    "/items/",
    status_code=201,
    response_model=CreateItemResponse,
)
async def create_item(item: Item):
    global NEXT_ID
    item_with_tax = _with_tax(item)
    async with ITEMS_LOCK:
        item_id = NEXT_ID
        NEXT_ID += 1
        ITEMS[item_id] = item_with_tax
    return {
        "status": "success",
        "data": {
            "item_id": item_id,
            "item": item_with_tax.model_dump(),
        },
    }

@app.put(
    "/items/{item_id}",
    response_model=UpdateItemResponse,
)
async def update_item(
    item_id: int,
    item: Item,
    confirmed: bool = False,
):
    if item_id not in ITEMS:
        raise HTTPException(status_code=404, detail=f"Item with id {item_id} not found.")
    item_with_tax = _with_tax(item)
    async with ITEMS_LOCK:
        ITEMS[item_id] = item_with_tax
    result = {
        "item_id": item_id,
        "updated_data": item_with_tax.model_dump(),
        "status": "pending",
    }

    if confirmed:
        result.update({"status": "confirmed"})
    return {
        "status": "success",
        "data": result,
    }

@app.patch(
    "/items/{item_id}",
    response_model=UpdateItemResponse,
)
async def update_item_patch(
    item_id: int,
    item: ItemPatch,
    confirmed: bool = False,
):
    if item_id not in ITEMS:
        raise HTTPException(status_code=404, detail=f"Item with id {item_id} not found.")

    patch = item.model_dump(exclude_unset=True)
    if not patch:
        raise HTTPException(status_code=400, detail="No fields provided for patch update.")

    current = ITEMS[item_id]
    merged = current.model_dump(exclude={"price_with_tax"})
    merged.update(patch)

    merged_item = Item(**merged)
    item_with_tax = _with_tax(merged_item)
    async with ITEMS_LOCK:
        ITEMS[item_id] = item_with_tax
    result = {
        "item_id": item_id,
        "updated_data": item_with_tax.model_dump(),
        "status": "pending",
    }
    if confirmed:
        result.update({"status": "confirmed"})
    return {
        "status": "success",
        "data": result,
    }
    

@app.delete(
    "/items/{item_id}",
    status_code=204,
)
async def delete_item(item_id: int):
    async with ITEMS_LOCK:
        if item_id not in ITEMS:
            raise HTTPException(status_code=404, detail=f"Item with id {item_id} not found.")
        del ITEMS[item_id]
    return None