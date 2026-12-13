import re
from typing import Annotated

from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator

PASSWORD_RE = re.compile(r"^(?=.*[A-Z])(?=.*[$%&!:])[A-Za-z\d$%&!:]{8,}$")
PHONE_RE = re.compile(r"^\+7\d{10}$")


class UserRegister(BaseModel):
    full_name: str = Field(min_length=1, max_length=255)
    email: EmailStr
    phone: str
    password: str
    password_confirm: str

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        if not PASSWORD_RE.fullmatch(value):
            raise ValueError(
                "Пароль: минимум 8 символов, латиница, заглавная буква и спецсимвол $%&!:"
            )
        return value

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        if not PHONE_RE.fullmatch(value):
            raise ValueError("Телефон должен быть в формате +7XXXXXXXXXX")
        return value

    @model_validator(mode="after")
    def passwords_match(self):
        if self.password != self.password_confirm:
            raise ValueError("Пароли не совпадают")
        return self


class UserOut(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    phone: str
    is_admin: bool

    model_config = {"from_attributes": True}


class LoginRequest(BaseModel):
    login: str = Field(description="Email или телефон")
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ProductCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    price: int = Field(ge=0)
    is_active: bool = True


class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    price: int | None = Field(default=None, ge=0)
    is_active: bool | None = None


class ProductOut(BaseModel):
    id: int
    name: str
    price: int
    is_active: bool

    model_config = {"from_attributes": True}


class CartItemIn(BaseModel):
    product_id: int
    quantity: int = Field(default=1, ge=1)


class CartItemOut(BaseModel):
    product_id: int
    name: str
    price: int
    quantity: int
    subtotal: int


class CartOut(BaseModel):
    items: list[CartItemOut]
    total: int
