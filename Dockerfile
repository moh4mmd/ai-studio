# 1. النظام الأساسي: لينكس خفيف نازل عليه بايثون 3.12 جاهز
FROM python:3.12-slim

# 2. إنشاء والدخول لمجلد الشغل جوا الحاوية
WORKDIR /app

# 3. نسخ ملف المكتبات أولاً وتنزيلها (للاستفادة من الكاش)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. نسخ باقي ملفات المشروع (main.py, ai_router.py, ...)
COPY . .

# 5. توثيق المنفذ يلي رح يشتغل عليه السيرفر جوا الحاوية
EXPOSE 8000

# 6. أمر تشغيل السيرفر لحظة إقلاع الحاوية
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]