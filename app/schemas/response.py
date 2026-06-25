from typing import Any, Literal, Union

from pydantic import BaseModel

from app.schemas.item import ItemWithTax


class ErrorDetail(BaseModel):
    code: str
    message: str
    details: Any | None = None


class ErrorEnvelope(BaseModel):
    status: Literal["error"] = "error"
    error: ErrorDetail


class GetItemData(BaseModel):
    item_id: int
    q: str | None = None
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
    q: str | None = None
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
