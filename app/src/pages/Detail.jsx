import { useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import useKoleksi from '../hooks/useKoleksi.js'

export default function Detail() {
  const { id } = useParams()
  const navigate = useNavigate()

  const { items, loading, error, hapus } = useKoleksi()

  const [galat, setGalat] = useState('')
  const [menghapus, setMenghapus] = useState(false)

  const item = items.find((i) => String(i.id) === id)

  const konfirmasiHapus = async () => {
    if (!window.confirm(`Hapus "${item.judul}"?`)) return

    try {
      setMenghapus(true)
      setGalat('')

      await hapus(item.id)

      navigate('/koleksi')
    } catch (err) {
      setGalat(err.message)
    } finally {
      setMenghapus(false)
    }
  }

  if (loading) return <p>Memuat data...</p>

  if (error) return <p role="alert">Gagal memuat: {error}</p>

  if (!item) {
    return (
      <section>
        <h1>Item tidak ditemukan</h1>
        <Link to="/koleksi">Kembali ke koleksi</Link>
      </section>
    )
  }

  return (
    <section>
      <h1>{item.judul}</h1>

      <dl>
        <dt>Kategori</dt>
        <dd>{item.kategori}</dd>

        <dt>Tanggal</dt>
        <dd>{item.tanggal}</dd>

        <dt>Durasi (menit)</dt>
        <dd>{item.durasi}</dd>

        <dt>Kalori Terbakar</dt>
        <dd>{item.kalori}</dd>
      </dl>

      {galat && <p role="alert">{galat}</p>}

      <div className="aksi">
        <button
          type="button"
          onClick={konfirmasiHapus}
          disabled={menghapus}
        >
          {menghapus ? 'Menghapus...' : 'Hapus'}
        </button>

        <Link to="/koleksi">Kembali</Link>
      </div>
    </section>
  )
}