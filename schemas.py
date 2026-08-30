from pydantic import BaseModel


class ChatRequest(BaseModel):

    user_id: str

    message: str


class AppointmentRequest(BaseModel):

    user_id: str

    service: str

    appointment_date: str

    appointment_time: str