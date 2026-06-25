from pydantic import BaseModel, field_validator,TypeAdapter,Field,ValidationError
from typing import List

class Book(BaseModel):
    id: int
    title: str = Field(min_length=1)
    author: str

book_list_adapter = TypeAdapter(List[Book])

books = [
    Book(id=1, title="The Great Gatsby", author="F. Scott Fitzgerald"),
    Book(id=2, title="1984", author="George Orwell"),
    Book(id=3, title="To Kill a Mockingbird", author="Harper Lee"),
]

try:
    validated_books = book_list_adapter.validate_python(books)
    print(f"成功驗證了 {len(books)} 本書！")
    print(f"第三本書的 ID 型別：{books[2].id}") # 自動轉成 int
    
    json_books = book_list_adapter.dump_json(validated_books)
    print(json_books)
except ValidationError as e:
    print(e)

    