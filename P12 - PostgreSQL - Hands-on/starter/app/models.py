from datetime import datetime
from typing import Literal

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class Mahasiswa(Base):
    __tablename__ = "mahasiswa"

    id: Mapped[int] = mapped_column(primary_key=True)
    nim: Mapped[str] = mapped_column(String(9), unique=True, nullable=False)
    nama: Mapped[str] = mapped_column(Text, nullable=False)


class Matkul(Base):
    __tablename__ = "matkul"

    id: Mapped[int] = mapped_column(primary_key=True)
    kode: Mapped[str] = mapped_column(String(12), unique=True, nullable=False)
    nama: Mapped[str] = mapped_column(Text, nullable=False)
    sks: Mapped[int] = mapped_column(Integer, nullable=False)
    deskripsi: Mapped[str | None] = mapped_column(Text, nullable=True)

    __table_args__ = (CheckConstraint("sks BETWEEN 1 AND 6", name="sks_range"),)


class Krs(Base):
    __tablename__ = "krs"

    mahasiswa_id: Mapped[int] = mapped_column(ForeignKey("mahasiswa.id", ondelete="CASCADE"), primary_key=True)
    matkul_id: Mapped[int] = mapped_column(ForeignKey("matkul.id"), primary_key=True)
    semester: Mapped[int] = mapped_column(Integer, primary_key=True)


class Kategori(Base):
    __tablename__ = "kategori"

    id: Mapped[int] = mapped_column(primary_key=True)
    nama: Mapped[str] = mapped_column(String(60), unique=True, nullable=False)

    items: Mapped[list["Item"]] = relationship(back_populates="kategori")


class Item(Base):
    __tablename__ = "item"

    id: Mapped[int] = mapped_column(primary_key=True)
    kategori_id: Mapped[int] = mapped_column(ForeignKey("kategori.id"), nullable=False)
    judul: Mapped[str] = mapped_column(String(120), nullable=False)
    deskripsi: Mapped[str] = mapped_column(Text, nullable=False)
    lokasi: Mapped[str] = mapped_column(String(120), nullable=False)
    mulai: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    selesai: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="dijadwalkan")

    kategori: Mapped[Kategori] = relationship(back_populates="items")

    __table_args__ = (
        CheckConstraint("selesai > mulai", name="item_waktu"),
        CheckConstraint(
            "status IN ('dijadwalkan','berlangsung','selesai')", name="item_status"
        ),
    )
