from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from ai_router import router as ai_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🚀 AI Studio API اشتغل وجاهز لاستقبال الطلبات...")
    yield
    print("🛑 تم إغلاق السيرفر وتنظيف الموارد.")


app = FastAPI(
    title="AI Studio API",
    description="سيرفر ذكاء اصطناعي حقيقي يربط Gemini API ومعالجة الصور بـ Pillow",
    version="1.0.0",
    lifespan=lifespan,
)

# 1. السماح لأي واجهة أمامية (React / Next.js / Flutter) بالاتصال بالسيرفر
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. ربط كل مسارات الذكاء الاصطناعي من ملف ai_router.py
app.include_router(ai_router)


# 3. مسار رئيسي بسيط للتأكد إن السيرفر شغال
@app.get("/", tags=["Health"])
def read_root():
    return {
        "status": "running",
        "message": "AI Studio API is live! Open /docs to test the endpoints.",
    }