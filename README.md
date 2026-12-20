# ME009

سامانه هوشمند کمک‌داروسازی (سیستم کمک‌تصمیم‌گیری؛ جایگزین پزشک یا داروساز نیست).

## وضعیت فعلی (فاز ۱: تثبیت زیرساخت)

- ۱۰ Schema، ۴۴ جدول، ۵۳ کلید خارجی (SQLAlchemy 2.x)
- Alembic: مسیر فعال `migrations/` (دو Revision). `upgrade`، `downgrade` و `upgrade` مجدد روی PostgreSQL 16 تست شده است.
- API: فقط `/health` و `/health/db`
- موتور نسخه، ایمنی، شواهد و متخصص‌ها هنوز پیاده‌سازی **نشده‌اند**.

## راه‌اندازی (Windows / PowerShell)

```powershell
cd "E:\دارو\ME009"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
Copy-Item .env.example .env   # سپس مقادیر را در .env پر کنید
```

## تست‌ها

تست‌های unit/api بدون دیتابیس اجرا می‌شوند. تست‌های integration فقط با `ME009_TEST_DATABASE_URL` اجرا می‌شوند و
نام دیتابیس باید به `_test` ختم شود (در غیر این صورت تست رد می‌شود).

```powershell
python -m pytest -q                      # بدون دیتابیس: integration ها skip می‌شوند
$env:ME009_TEST_DATABASE_URL = "postgresql+psycopg://postgres:PASSWORD@localhost:5432/me009_migration_test"
python -m pytest -q                      # همه تست‌ها
```

## Migration

Migration روی هر دیتابیسی که نامش به `_test` ختم نشود رد می‌شود، مگر آنکه
`ME009_CONFIRM_MIGRATE_DB` برابر نام دقیق دیتابیس باشد. دستورهای فقط‌خواندنی (`current`، `check`، `history`) محدودیت ندارند.

بررسی SQL بدون اتصال به دیتابیس (بدون نیاز به رمز):

```powershell
alembic upgrade head --sql > migration_preview.sql
```

اجرا روی دیتابیس آزمایشی:

```powershell
$env:ME009_DB_PASSWORD = "PASSWORD"
$env:ME009_DB_NAME = "me009_migration_test"
alembic upgrade head
alembic current
alembic check
```

### اجرا روی دیتابیس اصلی `me009` (فقط پس از تأیید صریح)

```powershell
pg_dump -U postgres -d me009 -F c -f "E:\دارو\backups\me009_before_migration.dump"
$env:ME009_DB_NAME = "me009"
$env:ME009_CONFIRM_MIGRATE_DB = "me009"
alembic upgrade head
Remove-Item Env:ME009_CONFIRM_MIGRATE_DB
alembic current    # باید 7f5551010cd2 (head) نشان دهد
alembic check      # باید No new upgrade operations detected نشان دهد
```

بازگشت (فقط قبل از ثبت هر داده‌ای): `alembic downgrade base` با همان متغیرها.
