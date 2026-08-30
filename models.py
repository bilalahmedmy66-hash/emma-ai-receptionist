from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String

from database import Base


# ---------- USERS ----------

class User(Base):

    __tablename__ = "users"

    id = Column(
        Integer,
        primary_key=True
    )

    user_id = Column(
        String,
        unique=True
    )

    name = Column(
        String
    )


# ---------- CHAT HISTORY ----------

class ChatHistory(Base):

    __tablename__ = "chat_history"

    id = Column(
        Integer,
        primary_key=True
    )

    user_id = Column(
        String
    )

    user_message = Column(
        String
    )

    ai_reply = Column(
        String
    )


# ---------- APPOINTMENTS ----------

class Appointment(Base):

    __tablename__ = "appointments"

    id = Column(
        Integer,
        primary_key=True
    )

    user_id = Column(
        String
    )

    service = Column(
        String
    )

    appointment_date = Column(
        String
    )

    appointment_time = Column(
        String
    )