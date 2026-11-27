from sqlalchemy import String, Text, ForeignKey
from sqlalchemy.orm import (
    DeclarativeBase,
    relationship,
    Mapped,
    mapped_column
    )


class Base(DeclarativeBase):
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True, index=True)


class User(Base):
    __tablename__ = 'users'

    username: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False
    )
    profile: Mapped['Profile'] = relationship(
        'Profile',
        back_populates='user',
        cascade='all'
    )


class Profile(Base):
    __tablename__ = 'profiles'

    user_id: Mapped[int] = mapped_column(
        ForeignKey('users.id'), unique=True, nullable=False
    )
    bio: Mapped[str] | None = mapped_column(Text, nullable=True)
    user: Mapped['User'] = relationship(
        'User',
        back_populates='profile'
    )