from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from config import settings

# 1. المحرك (Engine): هاد "كبل الاتصال" الفعلي مع PostgreSQL عبر الرابط يلي بملف .env
engine = create_engine(settings.database_url)

# 2. مصنع الجلسات (SessionLocal): بيعطينا "جلسة عمل" مستقلة لكل طلب بيفوت عالسيرفر
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 3. الكلاس الأب (Base): كل جدول رح نكتبه بملف models.py رح يورّث منه
Base = declarative_base()


# 4. Dependency لـ FastAPI (متل verify_api_key تماماً)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()