from datetime import datetime
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import JSON
from database import Base

class User(Base):
    __tablename__ = 'users'
    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    phone: Mapped[str] = mapped_column(String(20))
    address_line: Mapped[str] = mapped_column(String(255))
    city: Mapped[str] = mapped_column(String(80))
    state: Mapped[str] = mapped_column(String(80))
    pincode: Mapped[str] = mapped_column(String(6))
    gstin: Mapped[str | None] = mapped_column(String(15), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    orders = relationship('Order', back_populates='user')

class Product(Base):
    __tablename__ = 'products'
    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(140), unique=True)
    name: Mapped[str] = mapped_column(String(160))
    category: Mapped[str] = mapped_column(String(40))
    price_inr: Mapped[int] = mapped_column(Integer)
    hsn_code: Mapped[str] = mapped_column(String(20))
    stock_qty: Mapped[int] = mapped_column(Integer, default=0)
    rating: Mapped[float] = mapped_column(Float, default=4.8)
    reviews_count: Mapped[int] = mapped_column(Integer, default=0)
    variants_json: Mapped[list] = mapped_column(JSON)
    specs_json: Mapped[list] = mapped_column(JSON)
    image_url: Mapped[str] = mapped_column(String(500))
    description: Mapped[str] = mapped_column(Text)

class PromoCode(Base):
    __tablename__ = 'promo_codes'
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(30), unique=True, index=True)
    discount_pct: Mapped[int] = mapped_column(Integer)
    active: Mapped[bool] = mapped_column(Boolean, default=True)

class Order(Base):
    __tablename__ = 'orders'
    id: Mapped[int] = mapped_column(primary_key=True)
    order_number: Mapped[str] = mapped_column(String(30), unique=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    subtotal_inr: Mapped[int] = mapped_column(Integer)
    discount_inr: Mapped[int] = mapped_column(Integer)
    shipping_inr: Mapped[int] = mapped_column(Integer)
    cgst_inr: Mapped[int] = mapped_column(Integer)
    sgst_inr: Mapped[int] = mapped_column(Integer)
    igst_inr: Mapped[int] = mapped_column(Integer)
    total_inr: Mapped[int] = mapped_column(Integer)
    promo_code: Mapped[str | None] = mapped_column(String(30), nullable=True)
    shipping_address_snapshot: Mapped[str] = mapped_column(Text)
    shipping_state: Mapped[str] = mapped_column(String(80))
    gateway: Mapped[str] = mapped_column(String(20))
    gateway_order_id: Mapped[str] = mapped_column(String(120))
    gateway_payment_id: Mapped[str | None] = mapped_column(String(120), nullable=True)
    payment_status: Mapped[str] = mapped_column(String(20), default='pending')
    order_status: Mapped[str] = mapped_column(String(20), default='confirmed')
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    user = relationship('User', back_populates='orders')
    items = relationship('OrderItem', back_populates='order', cascade='all, delete-orphan')

class OrderItem(Base):
    __tablename__ = 'order_items'
    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey('orders.id'))
    product_id: Mapped[int] = mapped_column(ForeignKey('products.id'))
    product_name: Mapped[str] = mapped_column(String(160))
    hsn_code: Mapped[str] = mapped_column(String(20))
    variant: Mapped[str] = mapped_column(String(100))
    unit_price_inr: Mapped[int] = mapped_column(Integer)
    quantity: Mapped[int] = mapped_column(Integer)
    order = relationship('Order', back_populates='items')

