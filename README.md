# Evos Delivery - Starter Monorepo
# EVOS Delivery Telegram Web App

To'liq funksional Telegram Web App delivery tizimi - EVOS uslubida



## 📁 Loyiha Strukturasi

```
evos-delivery/
├── backend/
│   ├── app.py                 # FastAPI application
│   ├── models.py              # SQLAlchemy models
│   ├── schemas.py             # Pydantic schemas
│   ├── database.py            # Database connection
│   ├── config.py              # Settings
│   ├── auth.py                # JWT authentication
│   ├── seed_data.py           # Test data script
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── bot/
│   ├── main.py                # Telegram bot
│   ├── config.py              # Bot config
│   ├── locales.py             # Translations
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── pages/
│   │   │   ├── Home.jsx
│   │   │   ├── Cart.jsx
│   │   │   ├── Checkout.jsx
│   │   │   └── Profile.jsx
│   │   ├── components/
│   │   │   ├── ProductCard.jsx
│   │   │   ├── CategorySlider.jsx
│   │   │   ├── CartButton.jsx
│   │   │   ├── BottomNav.jsx
│   │   │   └── ProductModal.jsx
│   │   ├── context/
│   │   │   ├── AppContext.jsx
│   │   │   └── CartContext.jsx
│   │   └── styles/
│   │       └── App.css
│   ├── package.json
│   └── .env.example
├── docker-compose.yml
├── .gitignore
└── README.md
```

## 🚀 Tezkor Ishga Tushirish

### Variant 1: Docker bilan (Tavsiya etiladi)

```bash
# 1. Loyihani klonlash
git clone <repo-url>
cd evos-delivery

# 2. .env fayllarini yaratish
cp backend/.env.example backend/.env
cp bot/.env.example bot/.env
cp frontend/.env.example frontend/.env

# 3. .env fayllarini to'ldirish
# backend/.env va bot/.env da TELEGRAM_BOT_TOKEN ni qo'ying

# 4. Docker bilan ishga tushirish
docker-compose up -d

# 5. Test ma'lumotlarni yuklash
docker-compose exec backend python seed_data.py
```

### Variant 2: Manual o'rnatish

#### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# .env faylini sozlash
cp .env.example .env
# DATABASE_URL, SECRET_KEY, TELEGRAM_BOT_TOKEN ni to'ldiring

# Database yaratish
python seed_data.py

# Ishga tushirish
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

#### Bot
```bash
cd bot
pip install -r requirements.txt

# .env sozlash
cp .env.example .env

# BOT_TOKEN, API_URL, WEBAPP_URL ni to'ldiring

# Ishga tushirish
python main.py
```

#### Frontend
```bash
cd frontend
npm install

# .env sozlash
cp .env.example .env
# REACT_APP_API_URL ni to'ldiring

# Ishga tushirish
npm start
```

## 📱 Telegram Bot Sozlash

### 1. Bot yaratish
1. [@BotFather](https://t.me/botfather) ga boring
2. `/newbot` buyrug'ini yuboring
3. Bot nomini va username'ini kiriting
4. Bot tokenini oling

### 2. Web App sozlash
1. BotFather'da `/mybots` → Sizning bot → Bot Settings
2. Menu Button → Edit Menu Button URL
3. URL kiriting: `https://your-domain.com` (yoki ngrok URL dev uchun)
4. ADMIN_IDS=YOUR_TELEGRAM_ID ozizgiz id qoyin

### 3. ngrok bilan test qilish (Development)
```bash
# Backend uchun
ngrok http 8000

# Frontend uchun
ngrok http 3000

# ngrok URL'larini .env fayllariga qo'ying
```

## 🔐 Default Admin Hisobi

- **Email**: admin@evos.uz
- **Password**: admin123

⚠️ **Muhim**: Production'da parolni o'zgartiring!

## 📊 API Documentation

Backend ishga tushgandan keyin:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Asosiy Endpointlar

**Public:**
- `GET /api/categories` - Kategoriyalar
- `GET /api/products` - Mahsulotlar
- `GET /api/branches` - Filiallar
- `POST /api/users` - Foydalanuvchi yaratish
- `POST /api/orders` - Buyurtma berish

**Admin (JWT required):**
- `POST /api/admin/login` - Admin login
- `GET /api/admin/dashboard` - Dashboard
- `GET /api/orders` - Barcha buyurtmalar
- `PATCH /api/orders/{id}` - Buyurtma holatini yangilash
- `POST /api/products` - Mahsulot qo'shish

## 🎨 EVOS Dizayn

**Ranglar:**
- Primary: `#00A651` (yashil)
- Secondary: `#FFB800` (sariq)
- Background: `#F5F5F5`

**Font:** Roboto, system-ui

## 📝 Buyurtma Oqimi

1. Foydalanuvchi `/start` yozadi
2. Bot WebApp tugmasini ko'rsatadi
3. Foydalanuvchi mahsulotlarni tanlaydi
4. Savatga qo'shadi
5. Checkout sahifasida ma'lumotlarni to'ldiradi
6. "Buyurtma berish" tugmasini bosadi
7. WebApp bot'ga ma'lumot yuboradi
8. Bot backend'ga POST so'rovi yuboradi
9. Backend buyurtmani saqlaydi
10. Bot foydalanuvchiga tasdiqlash xabarini yuboradi
11. Admin buyurtma holatini o'zgartiradi
12. Bot foydalanuvchiga bildirishnoma yuboradi

## 🧪 Test Qilish

### Backend testlari
```bash
cd backend
pytest
```

### API testlari (curl)
```bash
# Kategoriyalar
curl http://localhost:8000/api/categories

# Mahsulotlar
curl http://localhost:8000/api/products

# Admin login
curl -X POST http://localhost:8000/api/admin/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@evos.uz","password":"admin123"}'
```

## 🔧 Troubleshooting

### Bot javob bermayapti
```bash
# Webhook o'chirish
curl https://api.telegram.org/bot<YOUR_TOKEN>/deleteWebhook

# Bot statusini tekshirish
curl https://api.telegram.org/bot<YOUR_TOKEN>/getMe
```

### Database xatoligi
```bash
# SQLite uchun
rm backend/evos.db
python backend/seed_data.py

# PostgreSQL uchun
docker-compose down -v
docker-compose up -d
docker-compose exec backend python seed_data.py
```

### Frontend ishlamayapti
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
npm start
```

## 📦 Production Deploy

### Backend (Heroku/Railway/DigitalOcean)
```bash
# Gunicorn o'rnatish
pip install gunicorn

# Ishga tushirish
gunicorn app:app --workers 4 --worker-class uvicorn.workers.UvicornWorker
```

### Frontend (Vercel/Netlify)
```bash
npm run build
# build/ papkasini deploy qiling
```

### Bot (VPS/Cloud)
```bash
# Systemd service yaratish
sudo nano /etc/systemd/system/evos-bot.service

# Service konfiguratsiyasi
[Unit]
Description=EVOS Telegram Bot
After=network.target

[Service]
Type=simple
User=your-user
WorkingDirectory=/path/to/bot
ExecStart=/path/to/venv/bin/python main.py
Restart=always

[Install]
WantedBy=multi-user.target

# Enable va start
sudo systemctl enable evos-bot
sudo systemctl start evos-bot
```

## 🔒 Xavfsizlik

- ✅ JWT token autentifikatsiya
- ✅ Password hashing (bcrypt)
- ✅ CORS sozlamalari
- ✅ Input validatsiya (Pydantic)
- ✅ SQL injection himoyasi (SQLAlchemy ORM)
- ✅ Rate limiting (production uchun qo'shing)

## 📈 Monitoring

### Logs
```bash
# Backend logs
docker-compose logs -f backend

# Bot logs
docker-compose logs -f bot

# Barcha logs
docker-compose logs -f
```

## 🌐 Lokalizatsiya

Qo'llab-quvvatlanadigan tillar:
- 🇺🇿 O'zbekcha
- 🇷🇺 Ruscha

Til qo'shish:
1. `bot/locales.py` ga yangi til qo'shing
2. `frontend/src/context/AppContext.jsx` ga translations qo'shing

## 🤝 Contributing

1. Fork qiling
2. Feature branch yarating (`git checkout -b feature/AmazingFeature`)
3. Commit qiling (`git commit -m 'Add some AmazingFeature'`)
4. Push qiling (`git push origin feature/AmazingFeature`)
5. Pull Request oching

## 📄 License

MIT License

## 📞 Qo'llab-quvvatlash

Muammolar va takliflar uchun GitHub Issues'dan foydalaning.

## 🎉 Credits

Ishlab chiqilgan: EVOS Delivery Clone  
Versiya: 1.0.0  
Stack: FastAPI + Aiogram 3 + React + PostgreSQL

---

**Happy Coding! 🚀**# EVOS Delivery Telegram Web App

To'liq funksional Telegram Web App delivery tizimi - EVOS uslubida

## 📁 Loyiha Strukturasi

```
evos-delivery/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── category.py
│   │   │   ├── product.py
│   │   │   ├── order.py
│   │   │   └── branch.py
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── product.py
│   │   │   ├── order.py
│   │   │   └── branch.py
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── deps.py
│   │   │   ├── endpoints/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── users.py
│   │   │   │   ├── products.py
│   │   │   │   ├── orders.py
│   │   │   │   ├── branches.py
│   │   │   │   ├── payments.py
│   │   │   │   └── admin.py
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── user_service.py
│   │   │   ├── order_service.py
│   │   │   ├── payment_service.py
│   │   │   └── notification_service.py
│   │   └── utils/
│   │       ├── __init__.py
│   │       ├── auth.py
│   │       └── geo.py
│   ├── alembic/
│   │   ├── versions/
│   │   ├── env.py
│   │   └── alembic.ini
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── test_api.py
│   │   └── test_services.py
│   ├── requirements.txt
│   └── .env.example
├── bot/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── handlers/
│   │   ├── __init__.py
│   │   ├── start.py
│   │   ├── webapp.py
│   │   └── admin.py
│   ├── keyboards/
│   │   ├── __init__.py
│   │   ├── inline.py
│   │   └── reply.py
│   ├── middlewares/
│   │   ├── __init__.py
│   │   └── i18n.py
│   ├── locales/
│   │   ├── uz.json
│   │   └── ru.json
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── public/
│   │   ├── index.html
│   │   └── favicon.ico
│   ├── src/
│   │   ├── App.jsx
│   │   ├── index.jsx
│   │   ├── pages/
│   │   │   ├── Home.jsx
│   │   │   ├── Category.jsx
│   │   │   ├── Cart.jsx
│   │   │   ├── Checkout.jsx
│   │   │   ├── Address.jsx
│   │   │   └── Profile.jsx
│   │   ├── components/
│   │   │   ├── Header.jsx
│   │   │   ├── CategorySlider.jsx
│   │   │   ├── ProductCard.jsx
│   │   │   ├── ProductModal.jsx
│   │   │   ├── CartButton.jsx
│   │   │   └── BottomNav.jsx
│   │   ├── context/
│   │   │   ├── CartContext.jsx
│   │   │   └── AppContext.jsx
│   │   ├── services/
│   │   │   └── api.js
│   │   ├── utils/
│   │   │   └── telegram.js
│   │   ├── locales/
│   │   │   ├── uz.json
│   │   │   └── ru.json
│   │   └── styles/
│   │       └── global.css
│   ├── package.json
│   └── .env.example
├── admin/
│   ├── public/
│   │   └── index.html
│   ├── src/
│   │   ├── App.jsx
│   │   ├── index.jsx
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx
│   │   │   ├── Orders.jsx
│   │   │   ├── Products.jsx
│   │   │   ├── Branches.jsx
│   │   │   └── Login.jsx
│   │   ├── components/
│   │   │   ├── Sidebar.jsx
│   │   │   ├── OrderCard.jsx
│   │   │   └── ProductForm.jsx
│   │   ├── services/
│   │   │   └── api.js
│   │   └── styles/
│   │       └── admin.css
│   ├── package.json
│   └── .env.example
├── docker-compose.yml
├── .gitignore
└── README.md
```

## 🚀 Texnologiyalar

- **Backend**: FastAPI, SQLAlchemy, Alembic, Pydantic
- **Bot**: Aiogram 3.x
- **Frontend**: React, Telegram WebApp SDK
- **Admin**: React Admin
- **Database**: PostgreSQL
- **Payments**: Click, Payme
- **Deployment**: Docker, Docker Compose

## 📋 Talablar

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Docker & Docker Compose (ixtiyoriy)

## ⚙️ O'rnatish

### 1. Repository ni klonlash

```bash
git clone <repo-url>
cd evos-delivery
```

### 2. Backend o'rnatish

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# .env faylini yaratish
cp .env.example .env
# .env faylida quyidagilarni to'ldiring:
# DATABASE_URL=postgresql://user:password@localhost/evos_db
# SECRET_KEY=your-secret-key
# TELEGRAM_BOT_TOKEN=your-bot-token
```

### 3. Ma'lumotlar bazasini yaratish

```bash
# PostgreSQL'da database yaratish
createdb evos_db

# Migratsiyalarni bajarish
alembic upgrade head

# Test ma'lumotlarni yuklash (ixtiyoriy)
python scripts/seed_data.py
```

### 4. Bot o'rnatish

```bash
cd bot
pip install -r requirements.txt

# .env faylini yaratish
cp .env.example .env
# Bot tokenini va backend URL'ini to'ldiring
```

### 5. Frontend o'rnatish

```bash
cd frontend
npm install

# .env faylini yaratish
cp .env.example .env
# API URL'ini to'ldiring: REACT_APP_API_URL=http://localhost:8000
```

### 6. Admin panel o'rnatish

```bash
cd admin
npm install

# .env faylini yaratish
cp .env.example .env
```

## 🏃 Ishga tushirish

### Backend

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API dokumentatsiyasi: http://localhost:8000/docs

### Telegram Bot

```bash
cd bot
python main.py
```

### Frontend (development)

```bash
cd frontend
npm start
```

Frontend: http://localhost:3000

### Admin Panel

```bash
cd admin
npm start
```

Admin: http://localhost:3001

## 🐳 Docker bilan ishga tushirish

```bash
docker-compose up -d
```

Bu barcha servislarni (backend, bot, frontend, admin, postgres) ishga tushiradi.

## 📱 Telegram Bot Sozlash

1. [@BotFather](https://t.me/botfather) orqali bot yarating
2. Bot tokenini oling
3. Web App domenini sozlang:
   ```
   /mybots -> YourBot -> Bot Settings -> Menu Button -> Edit Menu Button URL
   ```
4. URL: `https://your-domain.com` (yoki ngrok URL dev uchun)

## 🔑 Admin Panel Kirish

Default admin hisobi:
- Email: `admin@evos.uz`
- Password: `admin123`

**⚠️ Muhim**: Ishlab chiqarishda admin parolini o'zgartiring!

## 📊 Database Schema

### Users
- id, telegram_id, name, phone, lang, addresses, created_at

### Categories
- id, name, order_index, image_url

### Products
- id, category_id, name, description, price, sale_price, image_url, is_active

### Orders
- id, user_id, address, branch_id, total, payment_type, status, created_at

### OrderItems
- id, order_id, product_id, name_snapshot, unit_price, quantity, options

### Branches
- id, name, address, lat, lon, work_hours, delivery_radius

## 🔄 Buyurtma Oqimi

1. Foydalanuvchi /start buyrug'ini yuboradi
2. Bot Web App ochish tugmasini ko'rsatadi
3. Foydalanuvchi mahsulotlar tanlaydi va savatga qo'shadi
4. Checkout sahifasida manzil va to'lov turini tanlaydi
5. Web App ma'lumotlarni botga yuboradi
6. Bot backend API'ga POST /api/orders qiladi
7. Backend buyurtmani saqlaydi va order_id qaytaradi
8. Bot foydalanuvchiga tasdiqlash xabarini yuboradi
9. Admin buyurtma holatini o'zgartiradi
10. Backend bot orqali foydalanuvchiga bildirishnoma yuboradi

## 🎨 EVOS Dizayn Elementlari

- **Asosiy rang**: #00A651 (EVOS yashil)
- **Ikkilamchi rang**: #FFB800 (sariq)
- **Font**: Roboto, system-ui
- **Border radius**: 12px-16px
- **Shadow**: 0 2px 8px rgba(0,0,0,0.1)

## 📝 API Endpoints

### Public Endpoints
- `GET /api/categories` - Kategoriyalar ro'yxati
- `GET /api/products` - Mahsulotlar (filter: category_id, search)
- `GET /api/products/{id}` - Mahsulot tafsiloti
- `GET /api/branches` - Filiallar ro'yxati
- `POST /api/users` - Foydalanuvchi yaratish/yangilash
- `POST /api/orders` - Buyurtma yaratish
- `POST /api/payments/callback` - To'lov callback

### Authenticated Endpoints (JWT)
- `GET /api/orders` - Barcha buyurtmalar (admin)
- `PATCH /api/orders/{id}` - Buyurtma holatini yangilash
- `POST /api/products` - Mahsulot qo'shish
- `PUT /api/products/{id}` - Mahsulot yangilash
- `DELETE /api/products/{id}` - Mahsulot o'chirish

## 🧪 Testlar

```bash
# Backend testlari
cd backend
pytest

# Frontend testlari
cd frontend
npm test
```

## 🌐 Lokalizatsiya

Qo'llab-quvvatlanadigan tillar:
- O'zbekcha (uz)
- Ruscha (ru)

Til fayllari: `locales/uz.json`, `locales/ru.json`

## 🔒 Xavfsizlik

- JWT token autentifikatsiya
- CORS sozlamalari
- Input validatsiya (Pydantic)
- SQL injection himoyasi (SQLAlchemy ORM)
- Rate limiting (ixtiyoriy)

## 📈 Monitoring va Logging

- Strukturali loglar (JSON format)
- Request/Response logging
- Error tracking
- Audit logs (admin harakatlari)

## 🚨 Troubleshooting

### Bot javob bermayapti
- Bot tokenini tekshiring
- Webhook o'chirilganini tekshiring: `/deleteWebhook`
- Backend ishlab turganini tekshiring

### Web App ochilmayapti
- Telegram'da Web App URL to'g'ri sozlanganini tekshiring
- HTTPS ishlatayotganingizni tekshiring (HTTP faqat localhost uchun)

### To'lov ishlamayapti
- Payment provider sozlamalarini tekshiring
- Callback URL'lar to'g'ri sozlanganini tekshiring

## 📞 Qo'llab-quvvatlash

Muammolar va takliflar uchun GitHub Issues'dan foydalaning.

## 📄 Litsenziya

MIT License

---

**Ishlab chiqilgan**: EVOS Delivery Clone
**Versiya**: 1.0.0