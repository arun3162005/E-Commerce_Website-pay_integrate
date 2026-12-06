from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator
from typing import Literal

INDIAN_STATES = {'Karnataka','Maharashtra','Delhi','Tamil Nadu','Telangana','Kerala','Gujarat','West Bengal','Rajasthan','Uttar Pradesh','Andhra Pradesh','Haryana','Punjab','Goa','Odisha','Bihar','Madhya Pradesh'}
class Address(BaseModel):
    address_line: str = Field(min_length=5, max_length=255)
    city: str = Field(min_length=2, max_length=80)
    state: str
    pincode: str = Field(pattern=r'^\d{6}$')
    phone: str = Field(pattern=r'^\+91\s?\d{10}$')
    gstin: str | None = Field(default=None, pattern=r'^[0-9A-Z]{15}$')
    @field_validator('gstin', mode='before')
    @classmethod
    def blank_gstin_is_none(cls, v):
        return None if v is None or (isinstance(v, str) and not v.strip()) else v
    @field_validator('state')
    @classmethod
    def valid_state(cls, v):
        if v not in INDIAN_STATES: raise ValueError('Select a valid Indian state')
        return v
class UserCreate(Address):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
class Login(BaseModel):
    email: EmailStr
    password: str
class UserOut(Address):
    model_config = ConfigDict(from_attributes=True)
    id: int; full_name: str; email: EmailStr
class AuthResponse(BaseModel):
    token: str; user: UserOut
class CartItem(BaseModel):
    product_id: int; quantity: int = Field(ge=1, le=20); variant: str = Field(min_length=1, max_length=100)
class CheckoutRequest(BaseModel):
    items: list[CartItem] = Field(min_length=1)
    promo_code: str | None = None
    shipping_address: Address
    shipping_state: str
    gateway: Literal['razorpay', 'upi_qr'] = 'razorpay'
    @field_validator('shipping_state')
    @classmethod
    def state_valid(cls, v):
        if v not in INDIAN_STATES: raise ValueError('Invalid shipping state')
        return v
class PromoRequest(BaseModel): code: str
class PaymentVerification(BaseModel):
    order_number: str
    razorpay_order_id: str | None = None
    razorpay_payment_id: str | None = None
    razorpay_signature: str | None = None
    sandbox_token: str | None = None

