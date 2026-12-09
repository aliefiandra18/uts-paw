from datetime import date

from pydantic import BaseModel, ConfigDict, Field


# Schema untuk menerima data jurnal
class ItemCreate(BaseModel):
    judul: str = Field(min_length=3, max_length=150)
    kategori: str
    tanggal: date
    durasi: int = Field(ge=0)
    kalori: int = Field(ge=0)


# Schema untuk memperbarui jurnal
class ItemUpdate(BaseModel):
    judul: str = Field(min_length=3, max_length=150)
    kategori: str
    tanggal: date
    durasi: int = Field(ge=0)
    kalori: int = Field(ge=0)


# Schema untuk menampilkan data jurnal
class ItemResponse(BaseModel):
    id: int
    judul: str
    kategori_id: int
    kategori: str
    tanggal: date
    durasi: int
    kalori: int


# Schema untuk menampilkan kategori
class KategoriResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nama: str
    deskripsi: str | None = None