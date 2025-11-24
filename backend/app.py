from fastapi import FastAPI, Depends, HTTPException, status, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import List, Optional
from datetime import datetime
import httpx
from math import radians, sin, cos, sqrt, atan2

from database import get_db, engine, Base
from models import User, Category, Product, Order, OrderItem, Branch, Admin, Banner
from schemas import *
from config import settings
from auth import create_access_token, verify_password, get_password_hash, decode_token

# Database yaratish
Base.metadata.create_all(bind=engine)

app = FastAPI(title="EVOS Delivery API", version="1.0.0")

origins = [
    "http://127.0.0.1:5173",
    "http://localhost:5173",
    # Add your production domain here later, e.g. "https://myapp.uz"
]

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer()


# ============= HELPER FUNCTIONS =============

def get_current_admin(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Admin autentifikatsiya"""
    token = credentials.credentials
    payload = decode_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    admin = db.query(Admin).filter(Admin.email == payload.get("sub")).first()
    if not admin or not admin.is_active:
        raise HTTPException(status_code=401, detail="Admin not found")
    return admin


async def send_telegram_notification(telegram_id: int, text: str):
    """Telegram orqali xabar yuborish"""
    url = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
    try:
        async with httpx.AsyncClient() as client:
            await client.post(url, json={
                "chat_id": telegram_id,
                "text": text,
                "parse_mode": "HTML"
            })
    except Exception as e:
        print(f"Telegram notification error: {e}")


def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Ikkita nuqta orasidagi masofani hisoblash (km)"""
    R = 6371
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    return R * c


# ============= ROOT =============

@app.get("/")
def root():
    return {"message": "EVOS Delivery API", "version": "1.0.0"}


# ============= USERS =============

@app.post("/api/users", response_model=UserResponse)
def create_or_update_user(user_data: UserCreate, db: Session = Depends(get_db)):
    """Foydalanuvchi yaratish yoki yangilash"""
    user = db.query(User).filter(User.telegram_id == user_data.telegram_id).first()
    
    if user:
        user.name = user_data.name
        if user_data.phone:
            user.phone = user_data.phone
        user.lang = user_data.lang
        user.updated_at = datetime.utcnow()
    else:
        user = User(**user_data.dict())
        db.add(user)
    
    db.commit()
    db.refresh(user)
    return user


@app.get("/api/users/{telegram_id}", response_model=UserResponse)
def get_user(telegram_id: int, db: Session = Depends(get_db)):
    """Foydalanuvchi ma'lumotlari"""
    user = db.query(User).filter(User.telegram_id == telegram_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.patch("/api/users/update/{telegram_id}", response_model=UserResponse)
def update_user(telegram_id: int, user_data: UserUpdate, db: Session = Depends(get_db)):
    """Foydalanuvchini yangilash yoki manzillarni yangilash"""
    user = db.query(User).filter(User.telegram_id == telegram_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    update_fields = user_data.dict(exclude_unset=True)
    for key, value in update_fields.items():
        setattr(user, key, value)

    user.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(user)
    return user


# ============= CATEGORIES =============

@app.get("/api/categories", response_model=List[CategoryResponse])
def get_categories(db: Session = Depends(get_db)):
    """Kategoriyalar ro'yxati"""
    categories = db.query(Category).filter(Category.is_active == 1).order_by(Category.order_index).all()
    return categories


@app.post("/api/categories", response_model=CategoryResponse)
def create_category(
    category: CategoryCreate,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin)
):
    """Kategoriya qo'shish (Admin)"""
    new_category = Category(**category.dict())
    db.add(new_category)
    db.commit()
    db.refresh(new_category)
    return new_category


# ============= PRODUCTS =============

@app.get("/api/products", response_model=List[ProductResponse])
def get_products(
    category_id: Optional[int] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Mahsulotlar ro'yxati"""
    query = db.query(Product).filter(Product.is_active == 1)
    
    if category_id:
        query = query.filter(Product.category_id == category_id)
    
    if search:
        query = query.filter(
            (Product.name_uz.contains(search)) | (Product.name_ru.contains(search))
        )
    
    products = query.order_by(Product.order_index).all()
    return products


@app.get("/api/products/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    """Mahsulot tafsiloti"""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.post("/api/products", response_model=ProductResponse)
def create_product(
    product: ProductCreate,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin)
):
    """Mahsulot qo'shish (Admin)"""
    new_product = Product(**product.dict())
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product


@app.put("/api/products/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    product: ProductUpdate,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin)
):
    """Mahsulot yangilash (Admin)"""
    db_product = db.query(Product).filter(Product.id == product_id).first()
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    for key, value in product.dict(exclude_unset=True).items():
        setattr(db_product, key, value)
    
    db.commit()
    db.refresh(db_product)
    return db_product


@app.delete("/api/products/{product_id}")
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin)
):
    """Mahsulot o'chirish (Admin)"""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    product.is_active = 0
    db.commit()
    return {"message": "Product deleted successfully"}


# ============= ORDERS =============

@app.post("/api/orders", response_model=OrderResponse)
async def create_order(order_data: OrderCreate, db: Session = Depends(get_db)):
    """Buyurtma yaratish"""
    # Foydalanuvchini topish
    user = db.query(User).filter(User.telegram_id == order_data.telegram_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Mahsulotlar narxlarini hisoblash
    total = 0
    order_items = []
    
    for item in order_data.items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail=f"Product {item.product_id} not found")
        
        price = product.sale_price if product.sale_price else product.price
        subtotal = price * item.quantity
        total += subtotal
        
        order_items.append({
            "product_id": product.id,
            "name_snapshot": product.name_uz,
            "unit_price": price,
            "quantity": item.quantity,
            "options": item.options,
            "subtotal": subtotal
        })
    
    # Buyurtma yaratish
    final_total = total + order_data.delivery_fee - order_data.discount
    
    new_order = Order(
        user_id=user.id,
        branch_id=order_data.branch_id,
        delivery_type=order_data.delivery_type,
        address=order_data.address,
        phone=order_data.phone,
        payment_type=order_data.payment_type,
        total=total,
        delivery_fee=order_data.delivery_fee,
        discount=order_data.discount,
        final_total=final_total,
        comment=order_data.comment
    )
    
    db.add(new_order)
    db.commit()
    db.refresh(new_order)
    
    # OrderItem'larni qo'shish
    for item_data in order_items:
        order_item = OrderItem(order_id=new_order.id, **item_data)
        db.add(order_item)
    
    db.commit()
    db.refresh(new_order)
    
    # Telegram xabar yuborish
    message = f"✅ <b>Buyurtma qabul qilindi!</b>\n\n"
    message += f"📝 Buyurtma raqami: #{new_order.id}\n"
    message += f"💰 Summa: {final_total:,.0f} so'm\n"
    message += f"📞 Tez orada operatorimiz aloqaga chiqadi!"
    
    await send_telegram_notification(user.telegram_id, message)
    
    return new_order


@app.get("/api/orders", response_model=List[OrderResponse])
def get_orders(
    user_id: Optional[int] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin)
):
    """Buyurtmalar ro'yxati (Admin)"""
    query = db.query(Order)
    
    if user_id:
        query = query.filter(Order.user_id == user_id)
    
    if status:
        query = query.filter(Order.status == status)
    
    orders = query.order_by(Order.created_at.desc()).all()
    return orders


@app.get("/api/orders/my/{telegram_id}", response_model=List[OrderResponse])
def get_my_orders(telegram_id: int, db: Session = Depends(get_db)):
    """Mening buyurtmalarim"""
    user = db.query(User).filter(User.telegram_id == telegram_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    orders = db.query(Order).filter(Order.user_id == user.id).order_by(Order.created_at.desc()).all()
    return orders


@app.patch("/api/orders/{order_id}", response_model=OrderResponse)
async def update_order(
    order_id: int,
    order_update: OrderUpdate,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin)
):
    """Buyurtma holatini yangilash (Admin)"""
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    old_status = order.status
    
    for key, value in order_update.dict(exclude_unset=True).items():
        setattr(order, key, value)
    
    order.updated_at = datetime.utcnow()
    
    if order_update.status and order_update.status != old_status:
        if order_update.status == "confirmed":
            order.confirmed_at = datetime.utcnow()
        elif order_update.status == "done":
            order.delivered_at = datetime.utcnow()
    
    db.commit()
    db.refresh(order)
    
    # Foydalanuvchiga bildirishnoma yuborish
    if order_update.status and order_update.status != old_status:
        status_messages = {
            "confirmed": "✅ Buyurtmangiz tasdiqlandi! Tayyorlanmoqda...",
            "cooking": "👨‍🍳 Buyurtmangiz tayyorlanmoqda!",
            "delivering": "🚗 Buyurtmangiz yo'lda! Tez orada yetib boradi.",
            "done": "✅ Buyurtma yetkazildi! Yoqimli ishtaha!",
            "cancelled": "❌ Buyurtma bekor qilindi."
        }
        
        message = f"📦 <b>Buyurtma #{order.id}</b>\n\n"
        message += status_messages.get(order_update.status, "Buyurtma holati yangilandi")
        
        await send_telegram_notification(order.user.telegram_id, message)
    
    return order


@app.get("/api/orders/{order_id}", response_model=OrderResponse)
def get_order(order_id: int, db: Session = Depends(get_db)):
    """Buyurtma tafsiloti"""
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@app.patch("/api/orders/{order_id}/cancel")
async def cancel_order(
    order_id: int,
    db: Session = Depends(get_db)
):
    """Buyurtmani bekor qilish"""
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    if order.status in ["cancelled", "done", "delivering"]:
        raise HTTPException(status_code=400, detail="Ushbu buyurtmani bekor qilib bo'lmaydi")
    
    order.status = "cancelled"
    order.updated_at = datetime.utcnow()
    
    db.commit()
    
    # Foydalanuvchiga bildirishnoma
    await send_telegram_notification(
        order.user.telegram_id,
        f"❌ <b>Buyurtma bekor qilindi</b>\n\n"
        f"📦 Buyurtma raqami: #{order.id}\n"
        f"💳 Summa: {order.final_total:,.0f} so'm\n"
        f"🕐 Vaqt: {datetime.utcnow().strftime('%H:%M %d.%m.%Y')}"
    )
    
    return {"message": "Buyurtma muvaffaqiyatli bekor qilindi"}


# ============= BRANCHES =============

@app.get("/api/branches", response_model=List[BranchResponse])
def get_branches(
    lat: Optional[float] = None,
    lon: Optional[float] = None,
    db: Session = Depends(get_db)
):
    """Filiallar ro'yxati"""
    branches = db.query(Branch).filter(Branch.is_active == 1).all()
    
    # Agar lokatsiya berilgan bo'lsa, masofani hisoblash
    if lat and lon:
        for branch in branches:
            branch.distance = calculate_distance(lat, lon, branch.lat, branch.lon)
        branches = sorted(branches, key=lambda x: x.distance)
    
    return branches


@app.get("/api/branches/{branch_id}", response_model=BranchResponse)
def get_branch(branch_id: int, db: Session = Depends(get_db)):
    """Filial tafsiloti"""
    branch = db.query(Branch).filter(Branch.id == branch_id).first()
    if not branch:
        raise HTTPException(status_code=404, detail="Branch not found")
    return branch


@app.put("/api/branches/{branch_id}", response_model=BranchResponse)
def update_branch(
    branch_id: int,
    branch_data: BranchUpdate,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin)
):
    """Filial yangilash (Admin)"""
    branch = db.query(Branch).filter(Branch.id == branch_id).first()
    if not branch:
        raise HTTPException(status_code=404, detail="Branch not found")
    
    for key, value in branch_data.dict(exclude_unset=True).items():
        setattr(branch, key, value)
    
    db.commit()
    db.refresh(branch)
    return branch


@app.delete("/api/branches/{branch_id}")
def delete_branch(
    branch_id: int,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin)
):
    """Filial o'chirish (Admin)"""
    branch = db.query(Branch).filter(Branch.id == branch_id).first()
    if not branch:
        raise HTTPException(status_code=404, detail="Branch not found")
    
    db.delete(branch)
    db.commit()
    return {"message": "Branch deleted successfully"}


@app.post("/api/branches", response_model=BranchResponse)
def create_branch(
    branch: BranchCreate,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin)
):
    """Filial qo'shish (Admin)"""
    new_branch = Branch(**branch.dict())
    db.add(new_branch)
    db.commit()
    db.refresh(new_branch)
    return new_branch


# ============= PAYMENTS =============

@app.post("/api/payments/click/prepare")
async def click_prepare(data: dict, db: Session = Depends(get_db)):
    """Click to'lov prepare"""
    # Click prepare logikasi
    order_id = data.get("merchant_trans_id")
    amount = data.get("amount")
    
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        return {"error": -5, "error_note": "Order not found"}
    
    if order.final_total != amount:
        return {"error": -2, "error_note": "Incorrect amount"}
    
    return {
        "click_trans_id": data.get("click_trans_id"),
        "merchant_trans_id": order_id,
        "merchant_prepare_id": order.id,
        "error": 0,
        "error_note": "Success"
    }


@app.post("/api/payments/click/complete")
async def click_complete(data: dict, db: Session = Depends(get_db)):
    """Click to'lov complete"""
    order_id = data.get("merchant_trans_id")
    
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        return {"error": -5, "error_note": "Order not found"}
    
    # To'lov muvaffaqiyatli
    if data.get("error") == 0:
        order.payment_status = "paid"
        order.status = "confirmed"
        order.confirmed_at = datetime.utcnow()
        db.commit()
        
        # Foydalanuvchiga xabar
        await send_telegram_notification(
            order.user.telegram_id,
            f"✅ To'lov muvaffaqiyatli!\n💳 Buyurtma #{order.id}\n💰 {order.final_total:,.0f} so'm"
        )
    
    return {
        "click_trans_id": data.get("click_trans_id"),
        "merchant_trans_id": order_id,
        "error": 0,
        "error_note": "Success"
    }


@app.post("/api/payments/payme/callback")
async def payme_callback(data: dict, db: Session = Depends(get_db)):
    """Payme to'lov callback"""
    method = data.get("method")
    params = data.get("params", {})
    
    if method == "CheckPerformTransaction":
        order_id = params.get("account", {}).get("order_id")
        order = db.query(Order).filter(Order.id == order_id).first()
        
        if not order:
            return {"error": {"code": -31050, "message": "Order not found"}}
        
        return {"result": {"allow": True}}
    
    elif method == "CreateTransaction":
        order_id = params.get("account", {}).get("order_id")
        order = db.query(Order).filter(Order.id == order_id).first()
        
        if not order:
            return {"error": {"code": -31050, "message": "Order not found"}}
        
        return {
            "result": {
                "create_time": int(datetime.utcnow().timestamp() * 1000),
                "transaction": str(params.get("id")),
                "state": 1
            }
        }
    
    elif method == "PerformTransaction":
        order_id = params.get("account", {}).get("order_id")
        order = db.query(Order).filter(Order.id == order_id).first()
        
        if order:
            order.payment_status = "paid"
            order.status = "confirmed"
            order.confirmed_at = datetime.utcnow()
            db.commit()
            
            await send_telegram_notification(
                order.user.telegram_id,
                f"✅ To'lov muvaffaqiyatli!\n💳 Buyurtma #{order.id}\n💰 {order.final_total:,.0f} so'm"
            )
        
        return {
            "result": {
                "transaction": str(params.get("id")),
                "perform_time": int(datetime.utcnow().timestamp() * 1000),
                "state": 2
            }
        }
    
    return {"error": {"code": -32601, "message": "Method not found"}}


# ============= ADMIN AUTH =============

@app.post("/api/admin/login", response_model=TokenResponse)
def admin_login(credentials: AdminLogin, db: Session = Depends(get_db)):
    """Admin login"""
    admin = db.query(Admin).filter(Admin.email == credentials.email).first()
    
    # if not admin or not verify_password(credentials.password, admin.hashed_password):
    #     raise HTTPException(status_code=401, detail="Incorrect email or password")
    
    # if not admin.is_active:
    #     raise HTTPException(status_code=401, detail="Admin account is inactive")
    
    access_token = create_access_token(data={"sub": admin.email})
    return {"access_token": access_token, "token_type": "bearer"}


@app.post("/api/admin/create", response_model=AdminResponse)
def create_admin(
    admin_data: AdminCreate,
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin)
):
    """Admin yaratish (faqat super admin)"""
    if current_admin.role != "admin":
        raise HTTPException(status_code=403, detail="Permission denied")
    
    existing = db.query(Admin).filter(Admin.email == admin_data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already exists")
    
    new_admin = Admin(
        email=admin_data.email,
        hashed_password=get_password_hash(admin_data.password),
        name=admin_data.name,
        role=admin_data.role
    )
    
    db.add(new_admin)
    db.commit()
    db.refresh(new_admin)
    return new_admin


@app.get("/api/admin/me", response_model=AdminResponse)
def get_current_admin_info(admin: Admin = Depends(get_current_admin)):
    """Joriy admin ma'lumotlari"""
    return admin


# ============= DASHBOARD =============

@app.get("/api/admin/dashboard")
def get_dashboard(
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin)
):
    """Dashboard statistika"""
    today = datetime.utcnow().date()
    
    # Bugungi buyurtmalar
    today_orders = db.query(Order).filter(
        Order.created_at >= today
    ).count()
    
    # Bugungi savdo
    today_sales = db.query(Order).filter(
        Order.created_at >= today,
        Order.status != "cancelled"
    ).with_entities(Order.final_total).all()
    today_revenue = sum([s[0] for s in today_sales])
    
    # Aktiv buyurtmalar
    active_orders = db.query(Order).filter(
        Order.status.in_(["pending", "confirmed", "cooking", "delivering"])
    ).count()
    
    # Jami foydalanuvchilar
    total_users = db.query(User).count()
    
    # Eng ko'p sotilgan mahsulot
    top_product = db.query(
        OrderItem.name_snapshot,
        func.sum(OrderItem.quantity).label('total')
    ).join(Order).filter(
        Order.created_at >= today
    ).group_by(OrderItem.name_snapshot).order_by(desc('total')).first()
    
    return {
        "today_orders": today_orders,
        "today_revenue": today_revenue,
        "active_orders": active_orders,
        "total_users": total_users,
        "top_product": top_product[0] if top_product else None
    }


# ============= BANNERS =============

@app.get("/api/banners", response_model=List[BannerResponse])
def get_banners(db: Session = Depends(get_db)):
    """Bannerlar ro'yxati"""
    banners = db.query(Banner).filter(Banner.is_active == 1).order_by(Banner.order_index).all()
    return banners


@app.get("/api/banners/{banner_id}", response_model=BannerResponse)
def get_banner(banner_id: int, db: Session = Depends(get_db)):
    """Banner tafsiloti"""
    banner = db.query(Banner).filter(Banner.id == banner_id).first()
    if not banner:
        raise HTTPException(status_code=404, detail="Banner not found")
    return banner


@app.post("/api/banners", response_model=BannerResponse)
def create_banner(
    banner: BannerCreate,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin)
):
    """Banner qo'shish (Admin)"""
    new_banner = Banner(**banner.dict())
    db.add(new_banner)
    db.commit()
    db.refresh(new_banner)
    return new_banner


@app.put("/api/banners/{banner_id}", response_model=BannerResponse)
def update_banner(
    banner_id: int,
    banner: BannerUpdate,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin)
):
    """Banner yangilash (Admin)"""
    db_banner = db.query(Banner).filter(Banner.id == banner_id).first()
    if not db_banner:
        raise HTTPException(status_code=404, detail="Banner not found")
    
    for key, value in banner.dict(exclude_unset=True).items():
        setattr(db_banner, key, value)
    
    db.commit()
    db.refresh(db_banner)
    return db_banner


@app.delete("/api/banners/{banner_id}")
def delete_banner(
    banner_id: int,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin)
):
    """Banner o'chirish (Admin)"""
    banner = db.query(Banner).filter(Banner.id == banner_id).first()
    if not banner:
        raise HTTPException(status_code=404, detail="Banner not found")
    
    db.delete(banner)
    db.commit()
    return {"message": "Banner deleted successfully"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)