from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    text
)

from backend.app.database.connection import Base


class User(Base):
    __tablename__ = "Users"

    user_id = Column("UserID", Integer, primary_key=True, index=True)
    username = Column("Username", String(50), nullable=False, unique=True)
    email = Column("Email", String(255), nullable=False, unique=True)
    created_at = Column(
        "CreatedAt",
        DateTime,
        server_default=text("GETUTCDATE()")
    )


class Video(Base):
    __tablename__ = "Videos"

    video_id = Column("VideoID", Integer, primary_key=True, index=True)
    user_id = Column(
        "UserID",
        Integer,
        ForeignKey("Users.UserID"),
        nullable=False
    )
    caption = Column("Caption", String(500), nullable=True)
    blob_name = Column("BlobName", String(500), nullable=False)
    upload_date = Column(
        "UploadDate",
        DateTime,
        server_default=text("GETUTCDATE()")
    )


class Like(Base):
    __tablename__ = "Likes"

    user_id = Column(
        "UserID",
        Integer,
        ForeignKey("Users.UserID"),
        primary_key=True
    )
    video_id = Column(
        "VideoID",
        Integer,
        ForeignKey("Videos.VideoID"),
        primary_key=True
    )
    created_at = Column(
        "CreatedAt",
        DateTime,
        server_default=text("GETUTCDATE()")
    )


class Comment(Base):
    __tablename__ = "Comments"

    comment_id = Column("CommentID", Integer, primary_key=True, index=True)
    user_id = Column(
        "UserID",
        Integer,
        ForeignKey("Users.UserID"),
        nullable=False
    )
    video_id = Column(
        "VideoID",
        Integer,
        ForeignKey("Videos.VideoID"),
        nullable=False
    )
    comment_text = Column("CommentText", String(1000), nullable=False)
    created_at = Column(
        "CreatedAt",
        DateTime,
        server_default=text("GETUTCDATE()")
    )