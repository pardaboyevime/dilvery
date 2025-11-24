from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List, Dict
from datetime import datetime


# ============= USER SCHEMAS =============

class UserCreate(BaseModel):
    telegram_id: int
    name: str
    phone: Optional[str] = None
    lang: str = "uz"

class UserUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    lang: Optional[str] = None
    addresses: Optional[List[Dict]] = None
    default_address_index: Optional[int] = None

class UserResponse(BaseModel):
    id: int
    telegram_id: int
    name: str
    phone: Optional[str]
    lang: str
    addresses: List[Dict]
    default_address_index: Optional[int]
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


# ============= CATEGORY SCHEMAS =============

class CategoryCreate(BaseModel):
    name_uz: str
    name_ru: str
    order_index: int = 0
    image_url: Optional[str] = None

class CategoryResponse(BaseModel):
    id: int
    name_uz: str
    name_ru: str
    order_index: int
    image_url: Optional[str]
    is_active: int
    
    class Config:
        from_attributes = True


# ============= PRODUCT SCHEMAS =============

class ProductCreate(BaseModel):
    category_id: int
    name_uz: str
    name_ru: str
    description_uz: Optional[str] = None
    description_ru: Optional[str] = None
    price: float
    sale_price: Optional[float] = None
    image_url: Optional[str] = None
    order_index: int = 0
    options: List[Dict] = []

class ProductUpdate(BaseModel):
    category_id: Optional[int] = None
    name_uz: Optional[str] = None
    name_ru: Optional[str] = None
    description_uz: Optional[str] = None
    description_ru: Optional[str] = None
    price: Optional[float] = None
    sale_price: Optional[float] = None
    image_url: Optional[str] = None
    is_active: Optional[int] = None
    order_index: Optional[int] = None
    options: Optional[List[Dict]] = None

class ProductResponse(BaseModel):
    id: int
    category_id: int
    name_uz: str
    name_ru: str
    description_uz: Optional[str]
    description_ru: Optional[str]
    price: float
    sale_price: Optional[float]
    image_url: Optional[str]
    is_active: int
    order_index: int
    options: List[Dict]
    
    class Config:
        from_attributes = True


# ============= ORDER SCHEMAS =============

class OrderItemCreate(BaseModel):
    product_id: int
    quantity: int
    options: Dict = {}

class OrderItemResponse(BaseModel):
    id: int
    product_id: int
    name_snapshot: str
    unit_price: float
    quantity: int
    options: Dict
    subtotal: float
    
    class Config:
        from_attributes = True

class OrderCreate(BaseModel):
    telegram_id: int
    items: List[OrderItemCreate]
    delivery_type: str = "delivery"
    address: Optional[str] = None
    branch_id: Optional[int] = None
    phone: str
    payment_type: str = "cash"
    comment: Optional[str] = None
    delivery_fee: float = 0
    discount: float = 0

class OrderUpdate(BaseModel):
    status: Optional[str] = None
    payment_status: Optional[str] = None
    admin_comment: Optional[str] = None

class OrderResponse(BaseModel):
    id: int
    user_id: int
    branch_id: Optional[int]
    delivery_type: str
    address: Optional[str]
    phone: str
    payment_type: str
    payment_status: str
    total: float
    delivery_fee: float
    discount: float
    final_total: float
    status: str
    comment: Optional[str]
    admin_comment: Optional[str]
    created_at: datetime
    updated_at: datetime
    items: List[OrderItemResponse]
    
    class Config:
        from_attributes = True

# ============= BRANCH SCHEMAS =============

class BranchCreate(BaseModel):
    name_uz: str
    name_ru: str
    address_uz: str
    address_ru: str
    lat: float
    lon: float
    phone: Optional[str] = None
    work_hours: str = "09:00-23:00"
    delivery_radius: float = 5.0

class BranchResponse(BaseModel):
    id: int
    name_uz: str
    name_ru: str
    address_uz: str
    address_ru: str
    lat: float
    lon: float
    phone: Optional[str]
    work_hours: str
    delivery_radius: float
    is_active: int
    
    class Config:
        from_attributes = True

class BranchUpdate(BaseModel):
    name_uz: Optional[str] = None
    name_ru: Optional[str] = None
    address_uz: Optional[str] = None
    address_ru: Optional[str] = None
    phone: Optional[str] = None
    work_hours: Optional[str] = None
    lat: Optional[float] = None
    lon: Optional[float] = None
    is_active: Optional[int] = None


# ============= ADMIN SCHEMAS =============

class AdminLogin(BaseModel):
    email: EmailStr
    password: str

class AdminCreate(BaseModel):
    email: EmailStr
    password: str
    name: str
    role: str = "admin"

class AdminResponse(BaseModel):
    id: int
    email: str
    name: str
    role: str
    is_active: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ============= BANNER SCHEMAS =============

class BannerCreate(BaseModel):
    title: str
    image_url: str
    link_url: Optional[str] = None
    order_index: int = 0

class BannerUpdate(BaseModel):
    title: Optional[str] = None
    image_url: Optional[str] = None
    link_url: Optional[str] = None
    is_active: Optional[int] = None
    order_index: Optional[int] = None

class BannerResponse(BaseModel):
    id: int
    title: str
    image_url: str
    link_url: Optional[str]
    is_active: int
    order_index: int
    created_at: datetime
    
    class Config:
        from_attributes = True