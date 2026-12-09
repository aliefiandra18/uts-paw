
from fastapi import (
    FastAPI,
    Depends,
    HTTPException,
    status,
    Response
)
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.models import Kategori, Item
from app.schemas import (
    ItemCreate,
    ItemUpdate,
    ItemResponse,
    KategoriResponse
)


app = FastAPI(
    title="Jurnal Latihan Olahraga API",
    description="API untuk mengelola jurnal latihan olahraga",
    version="1.0.0"
)


# Mengizinkan frontend React mengakses backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Mengubah objek Item menjadi format response API
def format_item(item):
    return {
        "id": item.id,
        "judul": item.judul,
        "kategori_id": item.kategori_id,
        "kategori": item.kategori.nama,
        "tanggal": item.tanggal,
        "durasi": item.durasi,
        "kalori": item.kalori
    }


# Endpoint utama
@app.get("/")
def home():
    return {
        "message": "API Jurnal Latihan Olahraga berhasil dijalankan"
    }


# =====================================
# GET KATEGORI
# =====================================

@app.get(
    "/kategori",
    response_model=list[KategoriResponse]
)
def get_kategori(db: Session = Depends(get_db)):
    stmt = select(Kategori).order_by(Kategori.nama)
    return db.scalars(stmt).all()


# =====================================
# GET SEMUA ITEM
# =====================================

@app.get(
    "/item",
    response_model=list[ItemResponse]
)
def get_items(db: Session = Depends(get_db)):
    stmt = (
        select(Item)
        .options(selectinload(Item.kategori))
        .order_by(Item.tanggal.desc(), Item.id.desc())
    )

    items = db.scalars(stmt).all()

    return [format_item(item) for item in items]


# =====================================
# GET ITEM BERDASARKAN ID
# =====================================

@app.get(
    "/item/{item_id}",
    response_model=ItemResponse
)
def get_item(
    item_id: int,
    db: Session = Depends(get_db)
):
    item = db.scalar(
        select(Item)
        .options(selectinload(Item.kategori))
        .where(Item.id == item_id)
    )

    if item is None:
        raise HTTPException(
            status_code=404,
            detail="Jurnal latihan tidak ditemukan"
        )

    return format_item(item)


# =====================================
# POST ITEM
# =====================================

@app.post(
    "/item",
    response_model=ItemResponse,
    status_code=status.HTTP_201_CREATED
)
def create_item(
    data: ItemCreate,
    db: Session = Depends(get_db)
):
    kategori = db.scalar(
        select(Kategori).where(
            Kategori.nama == data.kategori
        )
    )

    if kategori is None:
        raise HTTPException(
            status_code=404,
            detail="Kategori tidak ditemukan"
        )

    item = Item(
        judul=data.judul,
        kategori_id=kategori.id,
        tanggal=data.tanggal,
        durasi=data.durasi,
        kalori=data.kalori
    )

    try:
        db.add(item)
        db.commit()
        db.refresh(item)

        # Memuat kembali relasi kategori
        db.refresh(item, attribute_names=["kategori"])

        return format_item(item)

    except Exception:
        db.rollback()
        raise


# =====================================
# PUT ITEM
# =====================================

@app.put(
    "/item/{item_id}",
    response_model=ItemResponse
)
def update_item(
    item_id: int,
    data: ItemUpdate,
    db: Session = Depends(get_db)
):
    item = db.get(Item, item_id)

    if item is None:
        raise HTTPException(
            status_code=404,
            detail="Jurnal latihan tidak ditemukan"
        )

    kategori = db.scalar(
        select(Kategori).where(
            Kategori.nama == data.kategori
        )
    )

    if kategori is None:
        raise HTTPException(
            status_code=404,
            detail="Kategori tidak ditemukan"
        )

    item.judul = data.judul
    item.kategori_id = kategori.id
    item.tanggal = data.tanggal
    item.durasi = data.durasi
    item.kalori = data.kalori

    db.commit()
    db.refresh(item)

    return format_item(item)


# =====================================
# DELETE ITEM
# =====================================

@app.delete(
    "/item/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_item(
    item_id: int,
    db: Session = Depends(get_db)
):
    item = db.get(Item, item_id)

    if item is None:
        raise HTTPException(
            status_code=404,
            detail="Jurnal latihan tidak ditemukan"
        )

    db.delete(item)
    db.commit()

    return Response(status_code=204)
