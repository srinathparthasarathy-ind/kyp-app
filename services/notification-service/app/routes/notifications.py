from fastapi import APIRouter
from pydantic import BaseModel, EmailStr

router = APIRouter(prefix="/notifications", tags=["notifications"])


class SendEmailRequest(BaseModel):
    to: EmailStr
    subject: str
    body: str


class PushNotificationRequest(BaseModel):
    user_id: str
    title: str
    message: str
    data: dict = {}


@router.post("/email")
async def send_email(body: SendEmailRequest):
    # TODO: integrate aiosmtplib when SMTP is configured
    return {"status": "queued", "to": body.to, "subject": body.subject}


@router.post("/push")
async def send_push(body: PushNotificationRequest):
    # TODO: integrate FCM / APNs
    return {"status": "queued", "user_id": body.user_id, "title": body.title}


@router.get("/health")
async def health():
    return {"status": "ok"}
