class ItemNotFoundError(Exception):
    def __init__(self, item_id: int) -> None:
        self.item_id = item_id
        super().__init__(f"Item with id {item_id} not found.")


class EmptyPatchError(Exception):
    def __init__(self, message: str="No fields provided for patch update.") -> None:
        self.message = message
        super().__init__(message)


class InvalidPaginationError(Exception):
    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)
