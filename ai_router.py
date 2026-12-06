import io
from fastapi import APIRouter, Depends, Header, HTTPException, UploadFile, File, Form
from fastapi.responses import StreamingResponse
from google import genai
from google.genai import types
from PIL import Image, ImageFilter
from google.genai.errors import APIError

from config import settings
from schemas import ChatRequest, ChatResponse

# 1. تجهيز عميل Gemini الرسمي باستخدام المفتاح المخزن بملف .env
gemini_client = genai.Client(api_key=settings.gemini_api_key)


# 2. فنكشن الحارس الأمني (بتفحص كلمة السر الخاصة فيك بكل طلب)
def verify_api_key(x_api_key: str = Header(..., description="كلمة السر الخاصة بسيرفرك")):
    if x_api_key != settings.api_secret_key:
        raise HTTPException(status_code=401, detail="مفتاح الحماية (x-api-key) غير صحيح!")
    return x_api_key


# 3. إنشاء الراوتر وقفل بابه بالحارس الأمني دفعة وحدة
router = APIRouter(
    prefix="/ai",
    tags=["AI Services"],
    dependencies=[Depends(verify_api_key)]
)


# 4. المسار الأول: شات حقيقي مع Gemini (يرد بالجواب كامل دفعة واحدة)
@router.post("/chat", response_model=ChatResponse)
async def chat_with_gemini(request: ChatRequest):
    models_to_try = ["gemini-3.5-flash-lite", "gemini-3.8-flash", "gemini-2.5-flash-lite"]

    for model_name in models_to_try:
        try:
            response = await gemini_client.aio.models.generate_content(
                model=model_name,
                contents=request.prompt,
                config=types.GenerateContentConfig(
                    system_instruction=request.system_instruction,
                    temperature=request.temperature,
                ),
            )
            return ChatResponse(model=model_name, reply=response.text)
        except APIError as e:
            if e.code == 503:
                continue  # إذا الموديل مشغول، بينتقل تلقائياً للي بعده
            raise HTTPException(status_code=e.code or 500, detail=e.message)

    raise HTTPException(
        status_code=503,
        detail="موديلات Gemini عليها ضغط حالياً، جرّب بعد دقيقة."
    )


# 5. المسار الثاني: شات بالبث المباشر (يرد كلمة بكلمة بشكل حي)
@router.post("/chat/stream")
async def chat_stream_with_gemini(request: ChatRequest):
    models_to_try = ["gemini-3.5-flash-lite", "gemini-3.8-flash", "gemini-2.5-flash-lite"]

    for model_name in models_to_try:
        try:
            # 1. الاتصال بيصير هون فعلياً جوا الـ try قبل إرجاع الرد
            stream = await gemini_client.aio.models.generate_content_stream(
                model=model_name,
                contents=request.prompt,
                config=types.GenerateContentConfig(
                    system_instruction=request.system_instruction,
                    temperature=request.temperature,
                ),
            )

            # 2. بعد ما نضمن إن الاتصال نجح، منمرر الـ stream للـ generator
            async def generate_chunks(active_stream):
                async for chunk in active_stream:
                    if chunk.text:
                        yield chunk.text

            return StreamingResponse(generate_chunks(stream), media_type="text/plain")

        except APIError as e:
            if e.code == 503:
                continue  # هلق فعلياً رح يلقط الـ 503 وينتقل للموديل التاني
            raise HTTPException(status_code=e.code or 500, detail=e.message)

    raise HTTPException(
        status_code=503,
        detail="موديلات Gemini عليها ضغط حالياً، جرّب بعد دقيقة."
    )


# 6. المسار الثالث: تحسين وتكبير الصور الحقيقي (باستخدام مكتبة Pillow)
@router.post("/upscale-image")
async def upscale_image(
    file: UploadFile = File(..., description="الصورة المراد تحسينها"),
    scale: int = Form(default=2, ge=2, le=4, description="نسبة التكبير من 2 إلى 4 أضعاف")
):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="الملف المرفوع ليس صورة صالحة!")

    # قراءة بيانات الصورة وفتحها بمكتبة Pillow
    image_bytes = await file.read()
    img = Image.open(io.BytesIO(image_bytes))

    # تكبير أبعاد الصورة بخوارزمية LANCZOS عالية الدقة
    new_size = (img.width * scale, img.height * scale)
    upscaled_img = img.resize(new_size, Image.Resampling.LANCZOS)

    # إضافة فلتر زيادة الحدة (Sharpen) لتحسين تفاصيل الصورة
    enhanced_img = upscaled_img.filter(ImageFilter.SHARPEN)

    # حفظ الصورة المعدلة بالذاكرة المؤقتة وإرسالها للتحميل
    output_buffer = io.BytesIO()
    enhanced_img.save(output_buffer, format="PNG")
    output_buffer.seek(0)

    return StreamingResponse(
        output_buffer,
        media_type="image/png",
        headers={"Content-Disposition": "attachment; filename=enhanced_image.png"}
    )