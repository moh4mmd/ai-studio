from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    prompt: str = Field(..., min_length=2, max_length=2000, description="السؤال الموجه لـ Gemini")
    system_instruction: str = Field(
        default="أنت مساعد برمجي ذكي، أجب بوضوح واختصار.",
        max_length=500,
        description="تحديد شخصية أو دور الذكاء الاصطناعي"
    )
    temperature: float = Field(default=0.7, ge=0.0, le=2.0, description="درجة الإبداع من 0 إلى 2")


class ChatResponse(BaseModel):
    model: str
    reply: str