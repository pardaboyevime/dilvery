"""
Test ma'lumotlarni database'ga yuklash scripti
"""
import sys
from sqlalchemy.orm import Session
from database import SessionLocal, engine
from models import Base, Category, Product, Branch, Admin
from auth import get_password_hash

def seed_database():
    db = SessionLocal()
    
    try:
        # Database yaratish
        Base.metadata.create_all(bind=engine)
        
        print("🌱 Seeding database...")
        
        # 1. KATEGORIYALAR
        categories_data = [
            {"name_uz": "Combo", "name_ru": "Комбо", "order_index": 1, "image_url": "https://via.placeholder.com/100"},
            {"name_uz": "Lavash", "name_ru": "Лаваш", "order_index": 2, "image_url": "https://via.placeholder.com/100"},
            {"name_uz": "Burger", "name_ru": "Бургер", "order_index": 3, "image_url": "https://via.placeholder.com/100"},
            {"name_uz": "Donar", "name_ru": "Донар", "order_index": 4, "image_url": "https://via.placeholder.com/100"},
            {"name_uz": "Xot-Dog", "name_ru": "Хот-Дог", "order_index": 5, "image_url": "https://via.placeholder.com/100"},
            {"name_uz": "Ichimliklar", "name_ru": "Напитки", "order_index": 6, "image_url": "https://via.placeholder.com/100"},
            {"name_uz": "Desert", "name_ru": "Десерты", "order_index": 7, "image_url": "https://via.placeholder.com/100"},
        ]
        
        categories = []
        for cat_data in categories_data:
            cat = Category(**cat_data)
            db.add(cat)
            categories.append(cat)
        
        db.commit()
        print(f"✅ {len(categories)} kategoriya qo'shildi")
        
        # 2. MAHSULOTLAR
        products_data = [
            # Combo
            {"category_id": 1, "name_uz": "EVOS Combo", "name_ru": "EVOS Комбо", 
             "description_uz": "Katta lavash, kartoshka fri va ichimlik", 
             "description_ru": "Большой лаваш, картофель фри и напиток",
             "price": 45000, "sale_price": 39000, "image_url": "https://via.placeholder.com/300", "order_index": 1},
            
            {"category_id": 1, "name_uz": "Mega Combo", "name_ru": "Мега Комбо",
             "description_uz": "2 ta lavash, katta kartoshka va 2 ta ichimlik",
             "description_ru": "2 лаваша, большой картофель и 2 напитка",
             "price": 75000, "sale_price": None, "image_url": "https://via.placeholder.com/300", "order_index": 2},
            
            # Lavash
            {"category_id": 2, "name_uz": "Klassik Lavash", "name_ru": "Классический Лаваш",
             "description_uz": "Tovuq go'shti, pomidor, bodring, sous",
             "description_ru": "Куриное мясо, помидор, огурец, соус",
             "price": 25000, "sale_price": 22000, "image_url": "https://via.placeholder.com/300", "order_index": 1},
            
            {"category_id": 2, "name_uz": "Pishloqli Lavash", "name_ru": "Сырный Лаваш",
             "description_uz": "Extra pishloq bilan",
             "description_ru": "С дополнительным сыром",
             "price": 28000, "sale_price": None, "image_url": "https://via.placeholder.com/300", "order_index": 2},
            
            {"category_id": 2, "name_uz": "Achchiq Lavash", "name_ru": "Острый Лаваш",
             "description_uz": "Achchiq sous bilan",
             "description_ru": "С острым соусом",
             "price": 26000, "sale_price": None, "image_url": "https://via.placeholder.com/300", "order_index": 3},
            
            # Burger
            {"category_id": 3, "name_uz": "Chizburger", "name_ru": "Чизбургер",
             "description_uz": "Mol go'shti, pishloq, sous",
             "description_ru": "Говядина, сыр, соус",
             "price": 30000, "sale_price": None, "image_url": "https://via.placeholder.com/300", "order_index": 1},
            
            {"category_id": 3, "name_uz": "Double Burger", "name_ru": "Двойной Бургер",
             "description_uz": "Ikki qavat go'sht",
             "description_ru": "Двойная котлета",
             "price": 42000, "sale_price": 38000, "image_url": "https://via.placeholder.com/300", "order_index": 2},
            
            # Ichimliklar
            {"category_id": 6, "name_uz": "Coca Cola 0.5L", "name_ru": "Coca Cola 0.5L",
             "description_uz": "Sovuq ichimlik",
             "description_ru": "Холодный напиток",
             "price": 8000, "sale_price": None, "image_url": "https://via.placeholder.com/300", "order_index": 1},
            
            {"category_id": 6, "name_uz": "Fanta 0.5L", "name_ru": "Fanta 0.5L",
             "description_uz": "Apelsinli ichimlik",
             "description_ru": "Апельсиновый напиток",
             "price": 8000, "sale_price": None, "image_url": "https://via.placeholder.com/300", "order_index": 2},
            
            # Desert
            {"category_id": 7, "name_uz": "Cheesecake", "name_ru": "Чизкейк",
             "description_uz": "Kremli tort",
             "description_ru": "Кремовый торт",
             "price": 18000, "sale_price": 15000, "image_url": "https://via.placeholder.com/300", "order_index": 1},
        ]
        
        for prod_data in products_data:
            product = Product(**prod_data)
            db.add(product)
        
        db.commit()
        print(f"✅ {len(products_data)} mahsulot qo'shildi")
        
        # 3. FILIALLAR
        branches_data = [
            {
                "name_uz": "EVOS Chilonzor", "name_ru": "EVOS Чиланзар",
                "address_uz": "Chilonzor, Bunyodkor ko'chasi 1", 
                "address_ru": "Чиланзар, улица Бунёдкор 1",
                "lat": 41.2856, "lon": 69.2034,
                "phone": "+998712000000", "work_hours": "09:00-23:00",
                "delivery_radius": 5.0
            },
            {
                "name_uz": "EVOS Sergeli", "name_ru": "EVOS Сергели",
                "address_uz": "Sergeli, Yangi Sergeli 5", 
                "address_ru": "Сергели, Янги Сергели 5",
                "lat": 41.2140, "lon": 69.2230,
                "phone": "+998712000001", "work_hours": "09:00-23:00",
                "delivery_radius": 5.0
            },
            {
                "name_uz": "EVOS Yunusobod", "name_ru": "EVOS Юнусабад",
                "address_uz": "Yunusobod, Amir Temur 15", 
                "address_ru": "Юнусабад, Амир Темур 15",
                "lat": 41.3344, "lon": 69.2890,
                "phone": "+998712000002", "work_hours": "09:00-23:00",
                "delivery_radius": 5.0
            },
        ]
        
        for branch_data in branches_data:
            branch = Branch(**branch_data)
            db.add(branch)
        
        db.commit()
        print(f"✅ {len(branches_data)} filial qo'shildi")
        
        # 4. ADMIN
        # Tekshirish: admin mavjudmi?
        existing_admin = db.query(Admin).filter(Admin.email == "admin@evos.uz").first()
        if not existing_admin:
            admin = Admin(
                email="admin@evos.uz",
                hashed_password=get_password_hash("admin123"),
                name="Super Admin",
                role="admin"
            )
            db.add(admin)
            db.commit()
            print("✅ Admin yaratildi (email: admin@evos.uz, password: admin123)")
        else:
            print("⚠️  Admin allaqachon mavjud")
        
        print("\n🎉 Database seeding completed!")
        print("\n📊 Jami:")
        print(f"   - Kategoriyalar: {len(categories_data)}")
        print(f"   - Mahsulotlar: {len(products_data)}")
        print(f"   - Filiallar: {len(branches_data)}")
        print(f"   - Admin: 1")
        
    except Exception as e:
        print(f"❌ Xatolik: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()