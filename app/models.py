from datetime import datetime
from app import db, login_manager
from flask_login import UserMixin
from sqlalchemy import String, Integer, Boolean, Text, DateTime, ForeignKey, CheckConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from flask_bcrypt import generate_password_hash, check_password_hash

@login_manager.user_loader
def load_user(user_id):
    return Users.query.get(int(user_id))

class Users(db.Model, UserMixin):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), onupdate=func.now())

    created_chats = relationship("Chat", back_populates="creator", cascade="all, delete")
    sent_messages = relationship("Message", back_populates="sender", cascade="all, delete")
    chat_memberships = relationship("ChatMember", back_populates="user", cascade="all, delete")

    @property
    def password(self):
        raise AttributeError("Palavra-passe não é acessível diretamente.")

    @password.setter
    def password(self, text_pass):
        self.password_hash = generate_password_hash(text_pass)
    
    def check_pass(self, tryed_pass):
        return check_password_hash(self.password_hash, tryed_pass)

    def __repr__(self):
        return f'User(name={self.name}, email={self.email})'
    
class Chat(db.Model):
    __tablename__ = "chats"
    __table_args__ = (
        CheckConstraint("type IN ('private', 'group', 'public')", name="check_chat_type"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    type: Mapped[str] = mapped_column(String(10), nullable=False)
    creator_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=True)
    title: Mapped[str] = mapped_column(String(255), nullable=True)
    is_joinable: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())

    creator = relationship("Users", back_populates="created_chats")
    members = relationship("ChatMember", back_populates="chat", cascade="all, delete")
    messages = relationship("Message", back_populates="chat", cascade="all, delete")


class ChatMember(db.Model):
    __tablename__ = "chat_members"
    __table_args__ = (
        db.UniqueConstraint("chat_id", "user_id", name="uq_chat_user"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    chat_id: Mapped[int] = mapped_column(ForeignKey("chats.id"), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    joined_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())

    chat = relationship("Chat", back_populates="members")
    user = relationship("Users", back_populates="chat_memberships")

class Message(db.Model):
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    chat_id: Mapped[int] = mapped_column(ForeignKey("chats.id"), nullable=False)
    sender_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())

    chat = relationship("Chat", back_populates="messages")
    sender = relationship("Users", back_populates="sent_messages")