# 🎬 Telegram Video Downloader Bot

Azərbaycan dilinde tam işlək Telegram Video Yükləmə Botu. YouTube, Instagram, Pinterest, Facebook və X (Twitter) platformalarından video endirən professional bot.

---

## 🚀 Xüsusiyyətlər

- ✅ **6 platforma** dəstəyi: YouTube, Instagram, Pinterest, Facebook, X/Twitter
- ✅ **Azərbaycan dili** — bütün mesaj, düymə və menyular
- ✅ **Qeydiyyat sistemi** — avtomatik istifadəçi qeydiyyatı
- ✅ **İstifadəçi profili** — yükləmə tarixi və statistika
- ✅ **Admin Paneli** — FastAPI əsaslı veb idarəetmə paneli
- ✅ **Rate Limiting** — spam mühafizəsi
- ✅ **Redis Cache** — sürətli FSM storage
- ✅ **PostgreSQL** — etibarlı məlumat bazası
- ✅ **Docker** — tam konteynerləşdirilmiş
- ✅ **Avtomatik Backup** — gündəlik yedəkləmə
- ✅ **Log sistemi** — fəaliyyət, xəta, yükləmə logları

---

## 📋 Tələblər

- Docker & Docker Compose
- Telegram Bot Token ([BotFather](https://t.me/BotFather)-dən alın)

---

## ⚡ Sürətli Başlanğıc

### 1. Layihəni klonlayın
```bash
git clone https://github.com/yourusername/video-downloader-bot.git
cd video-downloader-bot
```

### 2. Mühit dəyişənlərini konfiqurasiya edin
```bash
cp .env.example .env
nano .env
```

`.env` faylında bu sahələri doldurun:
```env
BOT_TOKEN=your_telegram_bot_token
ADMIN_IDS=your_telegram_id
POSTGRES_PASSWORD=güclü_şifrə
REDIS_PASSWORD=redis_şifrəsi
ADMIN_SECRET_KEY=ən_az_32_simvol_olan_gizli_açar
ADMIN_PASSWORD=admin_panel_şifrəsi
```

### 3. Botu işə salın
```bash
docker-compose up -d
```

### 4. İşlədiyini yoxlayın
```bash
docker-compose logs -f bot
```

---

## 🖥️ Admin Paneli

Admin paneli `http://localhost:8000` ünvanında açılır.

**Giriş:** `.env`-dəki `ADMIN_USERNAME` / `ADMIN_PASSWORD`

### Panel xüsusiyyətləri:
| Bölmə | Funksiya |
|-------|---------|
| İdarə Paneli | Ümumi statistika, platforma paylanması |
| İstifadəçilər | Siyahı, axtarış, bloklama/aktiv etmə |
| Statistika | Günlük yükləmə/istifadəçi qrafikləri |

---

## 📁 Layihə Strukturu

```
video_downloader_bot/
├── bot/
│   ├── handlers/          # Telegram handler-ları
│   │   ├── start.py       # /start, ana menyu
│   │   ├── download.py    # Video yükləmə axını
│   │   ├── profile.py     # Hesabım, Kömək, Əlaqə
│   │   └── admin.py       # Admin Telegram komandaları
│   ├── keyboards/         # Klaviatura düymələri
│   ├── middlewares/       # Rate limit, antispam, DB session
│   ├── services/
│   │   ├── downloader.py  # yt-dlp inteqrasiyası
│   │   └── cache.py       # Redis cache
│   ├── utils/
│   │   ├── messages.py    # Bütün Azərbaycan mətnlər
│   │   └── logger.py      # Log konfiqurasiyası
│   └── main.py            # Bot entry point
├── admin/
│   ├── routers/           # FastAPI endpoint-ləri
│   ├── templates/         # Admin UI (HTML)
│   └── main.py            # FastAPI app
├── database/
│   ├── models/            # SQLAlchemy modellər
│   ├── repositories/      # DB əməliyyatları
│   └── db.py              # Bağlantı idarəetməsi
├── config/
│   └── settings.py        # Pydantic konfiqurasiya
├── scripts/
│   ├── backup.sh          # Yedəkləmə skripti
│   ├── seed_data.py       # Test məlumatları
│   └── init_db.sql        # DB başlangıc
├── logs/                  # Log faylları
├── backups/               # Yedəklər
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .env.example
```

---

## 🤖 Bot Komandaları

### İstifadəçi komandaları:
| Komanda | Funksiya |
|---------|---------|
| `/start` | Botu başlat / qeydiyyat |
| 📥 Video Yüklə | Video yükləmə axını |
| 📊 Hesabım | Profil məlumatları |
| ℹ️ Kömək | İstifadə təlimatı |
| 📞 Əlaqə | Admin əlaqə məlumatları |

### Admin komandaları (yalnız ADMIN_IDS-dəkilər üçün):
| Komanda | Funksiya |
|---------|---------|
| `/stats` | Bot statistikası |
| `/block <id>` | İstifadəçini blokla |
| `/unblock <id>` | İstifadəçini aktiv et |
| `/user <id>` | İstifadəçi məlumatları |

---

## 🛡️ Təhlükəsizlik

- **Rate Limiting**: 60 saniyədə 5 mesaj
- **Anti-Spam**: Eyni mesajın tez-tez göndərilməsinin qarşısını alır
- **JWT Auth**: Admin paneli JWT token ilə qorunur
- **SQL Injection**: SQLAlchemy ORM istifadəsi ilə qorunma
- **Flood Protection**: Middleware səviyyəsində mühafizə

---

## 📊 Məlumat Bazası

| Cədvəl | Məzmun |
|--------|--------|
| `users` | Telegram ID, ad, blok statusu, yükləmə sayı |
| `downloads` | URL, platforma, status, fayl ölçüsü |
| `admins` | Admin hesabları (bcrypt şifrə) |
| `statistics` | Günlük statistika snapshot-ları |
| `settings` | Dinamik konfiqurasiya |

---

## 💾 Yedəkləmə

Backup konteyneri avtomatik olaraq PostgreSQL-i yedəkləyir:
```bash
# Manual backup
docker-compose exec backup /backup.sh

# Backup-ları göstər
ls -la backups/
```

---

## 📝 Loglar

```bash
# Bot logları
tail -f logs/app.log

# Yükləmə logları
tail -f logs/downloads.log

# Xəta logları
tail -f logs/errors.log

# İstifadəçi fəaliyyəti
tail -f logs/activity.log
```

---

## 🔄 Test Məlumatları

```bash
docker-compose exec bot python scripts/seed_data.py
```

---

## 🔧 Xidmətlər

| Xidmət | Port | Məqsəd |
|--------|------|--------|
| Bot | — | Telegram polling |
| Admin | 8000 | FastAPI admin paneli |
| PostgreSQL | 5432 | Əsas verilənlər bazası |
| Redis | 6379 | FSM & cache |

---

## 🆙 Yeniləmə

```bash
git pull
docker-compose build --no-cache
docker-compose up -d
```

---

## 📞 Dəstək

Sual və təkliflər üçün Telegram: @yourusername
