"""
User Request Model
Model for tracking task status per user request
"""
from sqlalchemy import String, DateTime, ForeignKey, Boolean, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from app.db.base import Base


class UserRequest(Base):
    """Table for tracking task status per user request"""
    __tablename__ = "user_requests"

    # Primary identifier
    id: Mapped[str] = mapped_column(String(64), primary_key=True)  # request_id
    
    # Related entity connections
    project_id: Mapped[str] = mapped_column(
        String(64), 
        ForeignKey("projects.id", ondelete="CASCADE"), 
        index=True, 
        nullable=False
    )
    
    # User message connection (1:1 relationship)
    user_message_id: Mapped[str] = mapped_column(
        String(64), 
        ForeignKey("messages.id", ondelete="CASCADE"), 
        unique=True,  # One request per message
        index=True, 
        nullable=False
    )
    
    # Execution session connection (1:1 or 1:N relationship possible)
    session_id: Mapped[str | None] = mapped_column(
        String(64), 
        ForeignKey("sessions.id", ondelete="SET NULL"), 
        index=True
    )
    
    # Request information
    instruction: Mapped[str] = mapped_column(Text, nullable=False)  # User request content
    request_type: Mapped[str] = mapped_column(String(16), default="act")  # act, chat
    
    # Completion status tracking
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    is_successful: Mapped[bool | None] = mapped_column(Boolean, nullable=True)  # None: in progress, True: success, False: failure
    
    # Execution result metadata  
    result_metadata: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # CLI 정보
    cli_type_used: Mapped[str | None] = mapped_column(String(32), nullable=True)
    model_used: Mapped[str | None] = mapped_column(String(64), nullable=True)
    
    # 타임스탬프
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    started_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    
    # Relationships
    project = relationship("Project", back_populates="user_requests")
    user_message = relationship("Message", foreign_keys=[user_message_id])
    session = relationship("Session", back_populates="user_requests")

    @property
    def duration_ms(self) -> int | None:
        """요청 처리 시간 계산 (밀리초)"""
        if self.started_at and self.completed_at:
            return int((self.completed_at - self.started_at).total_seconds() * 1000)
        return None

    @property 
    def status(self) -> str:
        """요청 상태 반환"""
        if not self.is_completed:
            return "pending" if not self.started_at else "running"
        elif self.is_successful is True:
            return "completed"
        else:
            return "failed"
            
    def __repr__(self) -> str:
        return f"<UserRequest(id={self.id}, status={self.status}, instruction='{self.instruction[:50]}...')>"