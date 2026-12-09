import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import useKoleksi from '../hooks/useKoleksi.js'
import './Tambah.css'

const AWAL = {
  judul: '',
  kategori: 'Kardio',
  tanggal: '',
  durasi: 0,
  kalori: 0,
}

export default function Tambah() {
  const { tambah, kategoriList, loading: memuatKategori, error } = useKoleksi()

  const navigate = useNavigate()
  const [form, setForm] = useState(AWAL)
  const [galat, setGalat] = useState('')
  const [mengirim, setMengirim] = useState(false)

  const ubah = (e) => {
    setForm({
      ...form,
      [e.target.name]: e.target.value,
    })
  }

  const simpan = async (e) => {
    e.preventDefault()
    setGalat('')

    if (form.judul.trim().length < 3) {
      setGalat('Judul wajib diisi, minimal 3 karakter.')
      return
    }

    if (!form.tanggal) {
      setGalat('Tanggal latihan wajib diisi.')
      return
    }

    if (!form.kategori) {
      setGalat('Silakan pilih kategori latihan.')
      return
    }

    try {
      setMengirim(true)

      await tambah({
        ...form,
        judul: form.judul.trim(),
        durasi: Number(form.durasi),
        kalori: Number(form.kalori),
      })

      navigate('/koleksi')
    } catch (err) {
      setGalat(err.message)
    } finally {
      setMengirim(false)
    }
  }

  if (memuatKategori) return <p>Memuat kategori...</p>

  if (error) {
    return <p role="alert">Gagal memuat kategori: {error}</p>
  }

  return (
    <form className="formulir" onSubmit={simpan} noValidate>
      <h1>Tambah Daftar Latihan Olahraga</h1>

      <label htmlFor="judul">Judul</label>
      <input
        id="judul"
        name="judul"
        value={form.judul}
        onChange={ubah}
        required
      />

      <label htmlFor="kategori">Kategori</label>
      <select
        id="kategori"
        name="kategori"
        value={form.kategori}
        onChange={ubah}
        required
      >
        {kategoriList.map((kategori) => (
          <option key={kategori.id} value={kategori.nama}>
            {kategori.nama}
          </option>
        ))}
      </select>

      <label htmlFor="tanggal">Tanggal</label>
      <input
        id="tanggal"
        name="tanggal"
        type="date"
        value={form.tanggal}
        onChange={ubah}
        required
      />

      <label htmlFor="durasi">Durasi</label>
      <select
        id="durasi"
        name="durasi"
        value={form.durasi}
        onChange={ubah}
      >
        <option value={0}>0 menit</option>
        <option value={15}>15 menit</option>
        <option value={30}>30 menit</option>
        <option value={45}>45 menit</option>
        <option value={60}>60 menit</option>
      </select>

      <label htmlFor="kalori">Kalori Terbakar</label>
      <input
        id="kalori"
        name="kalori"
        type="number"
        min="0"
        value={form.kalori}
        onChange={ubah}
      />

      {galat && <p role="alert">{galat}</p>}

      <button type="submit" disabled={mengirim || kategoriList.length === 0}>
        {mengirim ? 'Menyimpan...' : 'Simpan'}
      </button>
    </form>
  )
}