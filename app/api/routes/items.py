from typing import Union

from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import get_item_service
from app.exceptions import EmptyPatchError, InvalidPaginationError, ItemNotFoundError
from app.schemas.item import Item, ItemPatch
from app.schemas.response import (
    CreateItemResponse,
    GetItemResponse,
    ListItemsResponse,
    UpdateItemResponse,
)
from app.services.item_service import ItemService

router = APIRouter(prefix="/items", tags=["items"])


def _handle_service_errors(exc: Exception) -> None:
    if isinstance(exc, ItemNotFoundError):
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    if isinstance(exc, EmptyPatchError):
        raise HTTPException(status_code=400, detail=exc.message) from exc
    if isinstance(exc, InvalidPaginationError):
        raise HTTPException(status_code=400, detail=exc.message) from exc
    raise exc


@router.get("/{item_id}", response_model=GetItemResponse)
async def get_item(
    item_id: int,
    q: str | None = None,
    service: ItemService = Depends(get_item_service),
):
    """
    根據 item_id 查詢單一物品。
    可選的查詢參數 q 供自訂篩選或搜尋用途。
    錯誤處理：如果 item_id 不正確會返回 404 錯誤訊息。
    """

    data = await service.get_item(item_id, q)
    return {"status": "success", "data": data}


@router.get("/", response_model=ListItemsResponse)
async def list_items(
    q: str | None = None,
    offset: int = 0,
    limit: int = 50,
    service: ItemService = Depends(get_item_service),
):
    data = await service.list_items(q, offset, limit)
    return {"status": "success", "data": data}


@router.post("/", status_code=201, response_model=CreateItemResponse)
async def create_item(
    item: Item,
    service: ItemService = Depends(get_item_service),
):
    data = await service.create_item(item)
    return {"status": "success", "data": data}


@router.put("/{item_id}", response_model=UpdateItemResponse)
async def update_item(
    item_id: int,
    item: Item,
    confirmed: bool = False,
    service: ItemService = Depends(get_item_service),
):
    data = await service.update_item(item_id, item, confirmed)
    return {"status": "success", "data": data}


@router.patch("/{item_id}", response_model=UpdateItemResponse)
async def update_item_patch(
    item_id: int,
    item: ItemPatch,
    confirmed: bool = False,
    service: ItemService = Depends(get_item_service),
):
    data = await service.update_item_patch(item_id, item, confirmed)
    return {"status": "success", "data": data}


@router.delete("/{item_id}", status_code=204)
async def delete_item(
    item_id: int,
    service: ItemService = Depends(get_item_service),
):
    await service.delete_item(item_id)
    return None
