import json
from datetime import date
from pathlib import Path

from sqlalchemy import select

from app.database import SessionLocal
from app.models import Kategori, Item


# Lokasi file JSON dari frontend React
PROJECT_DIR = Path(__file__).resolve().parents[1]
JSON_PATH = PROJECT_DIR / "app" / "public" / "data" / "koleksi.json"


def seed_data():
    if not JSON_PATH.exists():
        raise FileNotFoundError(
            f"File koleksi.json tidak ditemukan: {JSON_PATH}"
        )

    # Membaca data awal dari JSON
    with open(JSON_PATH, "r", encoding="utf-8") as file:
        data = json.load(file)

    jumlah_kategori = 0
    jumlah_item = 0

    with SessionLocal() as db:
        try:
            # Mengambil nama kategori yang unik dari JSON
            nama_kategori = list(
                dict.fromkeys(item["kategori"] for item in data)
            )

            # Memasukkan kategori yang belum tersedia
            for nama in nama_kategori:
                kategori = db.scalar(
                    select(Kategori).where(Kategori.nama == nama)
                )

                if kategori is None:
                    db.add(Kategori(nama=nama))
                    jumlah_kategori += 1

            db.flush()

            # Membuat pemetaan nama kategori dengan ID
            kategori_map = {
                kategori.nama: kategori
                for kategori in db.scalars(select(Kategori)).all()
            }

            # Memasukkan jurnal latihan
            for item_data in data:
                tanggal = date.fromisoformat(item_data["tanggal"])

                # Mencegah data yang sama dimasukkan dua kali
                item_lama = db.scalar(
                    select(Item).where(
                        Item.judul == item_data["judul"],
                        Item.tanggal == tanggal
                    )
                )

                if item_lama is not None:
                    continue

                item_baru = Item(
                    judul=item_data["judul"],
                    kategori_id=kategori_map[
                        item_data["kategori"]
                    ].id,
                    tanggal=tanggal,
                    durasi=int(item_data["durasi"]),
                    kalori=int(item_data["kalori"])
                )

                db.add(item_baru)
                jumlah_item += 1

            db.commit()

            print("Proses pemindahan data berhasil!")
            print(f"Kategori baru ditambahkan: {jumlah_kategori}")
            print(f"Jurnal baru ditambahkan: {jumlah_item}")

        except Exception:
            db.rollback()
            raise


if __name__ == "__main__":
    seed_data()