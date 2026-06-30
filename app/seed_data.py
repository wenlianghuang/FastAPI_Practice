from app.schemas.item import Item

SEED_ITEMS: list[Item] = [
    Item(name="Apple", description="Fresh apple", price=10.0, tax=1.0),
    Item(name="Banana", description="Sweet banana", price=8.0, tax=0.5),
]