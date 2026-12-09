import { useCallback, useEffect, useState } from 'react'
import { KoleksiContext } from './koleksiContext.js'

const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

// Fungsi untuk berkomunikasi dengan FastAPI
async function requestAPI(endpoint, options = {}) {
  let response

  try {
    response = await fetch(`${API_URL}${endpoint}`, {
      ...options,
      headers: {
        ...(options.body ? { 'Content-Type': 'application/json' } : {}),
        ...options.headers,
      },
    })
  } catch {
    throw new Error('Tidak dapat terhubung ke server API.')
  }

  if (!response.ok) {
    let pesan = `Permintaan gagal (${response.status})`

    try {
      const data = await response.json()
      if (data.detail) {
        pesan = typeof data.detail === 'string'
          ? data.detail
          : JSON.stringify(data.detail)
      }
    } catch {
      // Menggunakan pesan error awal
    }

    throw new Error(pesan)
  }

  if (response.status === 204) return null

  return response.json()
}

// Mengurutkan jurnal berdasarkan tanggal terbaru
function urutkanItem(items) {
  return [...items].sort(
    (a, b) =>
      b.tanggal.localeCompare(a.tanggal) ||
      Number(b.id) - Number(a.id),
  )
}

export function KoleksiProvider({ children }) {
  const [items, setItems] = useState([])
  const [kategoriList, setKategoriList] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  // Mengambil data dari PostgreSQL melalui FastAPI
  const muat = useCallback(async () => {
    setLoading(true)
    setError(null)

    try {
      const [dataItem, dataKategori] = await Promise.all([
        requestAPI('/item'),
        requestAPI('/kategori'),
      ])

      setItems(urutkanItem(dataItem))
      setKategoriList(dataKategori)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    muat()
  }, [muat])

  // Menambahkan jurnal baru
  const tambah = async (item) => {
    const dataBaru = await requestAPI('/item', {
      method: 'POST',
      body: JSON.stringify({
        ...item,
        durasi: Number(item.durasi),
        kalori: Number(item.kalori),
      }),
    })

    setItems((lama) => urutkanItem([dataBaru, ...lama]))

    return dataBaru
  }

  // Mengubah jurnal
  const ubah = async (id, item) => {
    const dataUpdate = await requestAPI(`/item/${id}`, {
      method: 'PUT',
      body: JSON.stringify({
        ...item,
        durasi: Number(item.durasi),
        kalori: Number(item.kalori),
      }),
    })

    setItems((lama) =>
      urutkanItem(
        lama.map((data) =>
          String(data.id) === String(id) ? dataUpdate : data,
        ),
      ),
    )

    return dataUpdate
  }

  // Menghapus jurnal
  const hapus = async (id) => {
    await requestAPI(`/item/${id}`, {
      method: 'DELETE',
    })

    setItems((lama) =>
      lama.filter((item) => String(item.id) !== String(id)),
    )
  }

  return (
    <KoleksiContext.Provider
      value={{
        items,
        kategoriList,
        loading,
        error,
        tambah,
        ubah,
        hapus,
        muat,
      }}
    >
      {children}
    </KoleksiContext.Provider>
  )
}