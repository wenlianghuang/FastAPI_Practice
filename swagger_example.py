from fastapi import FastAPI

app = FastAPI()

@app.get("/items")
async def read_items():
    """
    這是一個取得物品清單範例API。
    這裡寫的註解會直接顯示在Swagger UI的API文件中。
    """
    return [{"item_id": "Foo"}, {"item_id": "Bar"}]
