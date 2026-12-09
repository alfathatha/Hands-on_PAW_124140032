from datetime import datetime
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from .database import get_db
from .models import Item, Kategori, Matkul

app = FastAPI(title="API KRS dengan PostgreSQL")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3001",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)


class MatkulIn(BaseModel):
    kode: str = Field(pattern=r"^IF\d{2}-\d{5}$")
    nama: str = Field(min_length=3)
    sks: int = Field(ge=1, le=6)
    deskripsi: str | None = None


class MatkulOut(BaseModel):
    id: int
    kode: str
    nama: str
    sks: int
    deskripsi: str | None = None


def _tangan(db: Session, kode: str) -> Matkul:
    row = db.scalars(select(Matkul).where(Matkul.kode == kode)).first()
    if row is None:
        raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")
    return row


@app.get("/matkul", response_model=list[MatkulOut])
def daftar_matkul(db: Session = Depends(get_db)):
    return db.scalars(select(Matkul).order_by(Matkul.kode)).all()


@app.get("/matkul/{kode}", response_model=MatkulOut)
def detail_matkul(kode: str, db: Session = Depends(get_db)):
    return _tangan(db, kode)


@app.post("/matkul", response_model=MatkulOut, status_code=201)
def tambah_matkul(payload: MatkulIn, db: Session = Depends(get_db)):
    if db.scalars(select(Matkul).where(Matkul.kode == payload.kode)).first():
        raise HTTPException(status_code=409, detail="Kode mata kuliah sudah ada")
    row = Matkul(**payload.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


@app.put("/matkul/{kode}", response_model=MatkulOut)
def ubah_matkul(kode: str, payload: MatkulIn, db: Session = Depends(get_db)):
    row = _tangan(db, kode)
    row.kode = kode
    row.nama = payload.nama
    row.sks = payload.sks
    db.commit()
    db.refresh(row)
    return row


@app.delete("/matkul/{kode}", status_code=204)
def hapus_matkul(kode: str, db: Session = Depends(get_db)):
    row = _tangan(db, kode)
    db.delete(row)
    db.commit()
    return None


# ================= STUDI KASUS UTS: AGENDA KAMPUS =================

class KategoriIn(BaseModel):
    nama: str = Field(min_length=2, max_length=60)


class KategoriOut(BaseModel):
    id: int
    nama: str


class ItemIn(BaseModel):
    kategori_id: int
    judul: str = Field(min_length=3, max_length=120)
    deskripsi: str = Field(min_length=3)
    lokasi: str = Field(min_length=3, max_length=120)
    mulai: datetime
    selesai: datetime
    status: Literal["dijadwalkan", "berlangsung", "selesai"] = "dijadwalkan"


class ItemOut(ItemIn):
    id: int
    kategori: KategoriOut


@app.get("/kategori", response_model=list[KategoriOut])
def daftar_kategori(db: Session = Depends(get_db)):
    return db.scalars(select(Kategori).order_by(Kategori.nama)).all()


@app.post("/kategori", response_model=KategoriOut, status_code=201)
def tambah_kategori(payload: KategoriIn, db: Session = Depends(get_db)):
    if db.scalars(select(Kategori).where(Kategori.nama == payload.nama)).first():
        raise HTTPException(status_code=409, detail="Kategori sudah ada")
    row = Kategori(**payload.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def _item(db: Session, item_id: int) -> Item:
    row = db.scalars(
        select(Item).options(selectinload(Item.kategori)).where(Item.id == item_id)
    ).first()
    if row is None:
        raise HTTPException(status_code=404, detail="Item agenda tidak ditemukan")
    return row


@app.get("/items", response_model=list[ItemOut])
def daftar_item(db: Session = Depends(get_db)):
    stmt = select(Item).options(selectinload(Item.kategori)).order_by(Item.mulai)
    return db.scalars(stmt).all()


@app.get("/items/{item_id}", response_model=ItemOut)
def detail_item(item_id: int, db: Session = Depends(get_db)):
    return _item(db, item_id)


@app.post("/items", response_model=ItemOut, status_code=201)
def tambah_item(payload: ItemIn, db: Session = Depends(get_db)):
    if payload.selesai <= payload.mulai:
        raise HTTPException(status_code=422, detail="selesai harus setelah mulai")
    if db.get(Kategori, payload.kategori_id) is None:
        raise HTTPException(status_code=404, detail="Kategori tidak ditemukan")
    row = Item(**payload.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)
    return _item(db, row.id)


@app.put("/items/{item_id}", response_model=ItemOut)
def ubah_item(item_id: int, payload: ItemIn, db: Session = Depends(get_db)):
    row = _item(db, item_id)
    if payload.selesai <= payload.mulai:
        raise HTTPException(status_code=422, detail="selesai harus setelah mulai")
    if db.get(Kategori, payload.kategori_id) is None:
        raise HTTPException(status_code=404, detail="Kategori tidak ditemukan")
    for field, value in payload.model_dump().items():
        setattr(row, field, value)
    db.commit()
    db.refresh(row)
    return _item(db, row.id)


@app.delete("/items/{item_id}", status_code=204)
def hapus_item(item_id: int, db: Session = Depends(get_db)):
    row = _item(db, item_id)
    db.delete(row)
    db.commit()
    return None
