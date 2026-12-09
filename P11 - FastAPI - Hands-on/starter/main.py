from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="API KRS")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA: list[dict] = [
    {"kode": "IF25-22014", "nama": "Pengembangan Aplikasi Web", "sks": 3},
    {"kode": "IF25-22017", "nama": "Pengembangan Aplikasi Mobile", "sks": 3},
    {"kode": "IF25-21012", "nama": "Basis Data", "sks": 3},
    {"kode": "IF25-21099", "nama": "Kerja Praktik", "sks": 2},
]

@app.get("/")
def beranda():
    return {"pesan": "API KRS berjalan"}


@app.get("/halo/{nama}")
def halo(nama: str):
    return {"pesan": f"Halo, {nama}!"}

@app.get("/matkul")
def daftar_matkul(sks: int | None = None, batas: int = 7):
    hasil = DATA
    if sks is not None:
        hasil = [matkul for matkul in DATA if matkul["sks"] == sks]
    return hasil[:batas]


class MatkulIn(BaseModel):
    kode: str = Field(pattern=r"^IF\d{2}-\d{5}$")
    nama: str = Field(min_length=3)
    sks: int = Field(ge=1, le=6)


class MatkulOut(MatkulIn):
    pass


@app.get("/matkul/{kode}")
def detail_matkul(kode: str):
    for matkul in DATA:
        if matkul["kode"] == kode:
            return matkul
    raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")


@app.post("/matkul", response_model=MatkulOut, status_code=201)
def tambah_matkul(matkul: MatkulIn):
    if any(item["kode"] == matkul.kode for item in DATA):
        raise HTTPException(status_code=409, detail="Kode mata kuliah sudah ada")
    DATA.append(matkul.model_dump())
    return matkul


@app.put("/matkul/{kode}", response_model=MatkulOut)
def ubah_matkul(kode: str, matkul: MatkulIn):
    for index, item in enumerate(DATA):
        if item["kode"] == kode:
            baru = matkul.model_dump()
            baru["kode"] = kode
            DATA[index] = baru
            return baru
    raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")


@app.delete("/matkul/{kode}", status_code=204)
def hapus_matkul(kode: str):
    for index, item in enumerate(DATA):
        if item["kode"] == kode:
            del DATA[index]
            return None
    raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")


# TODO tingkat 3: CORSMiddleware untuk http://localhost:3000
