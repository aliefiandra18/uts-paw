from datetime import date

from sqlalchemy import (
    String,
    Text,
    Integer,
    Date,
    ForeignKey,
    CheckConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Kategori(Base):
    __tablename__ = "kategori"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    nama: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False
    )

    deskripsi: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    # Relasi satu kategori memiliki banyak item
    items: Mapped[list["Item"]] = relationship(
        back_populates="kategori"
    )


class Item(Base):
    __tablename__ = "item"

    __table_args__ = (
        CheckConstraint(
            "durasi >= 0",
            name="ck_item_durasi_nonnegative"
        ),
        CheckConstraint(
            "kalori >= 0",
            name="ck_item_kalori_nonnegative"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    judul: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    kategori_id: Mapped[int] = mapped_column(
        ForeignKey("kategori.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    tanggal: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    durasi: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    kalori: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0
    )

    # Relasi ke tabel kategori
    kategori: Mapped["Kategori"] = relationship(
        back_populates="items"
    )