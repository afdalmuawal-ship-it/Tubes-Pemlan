"""Versi demo untuk hosting di Streamlit. Alamat database TIDAK ditulis di sini."""
import os
import threading
from collections import deque
from datetime import date, datetime, time, timedelta, timezone
from uuid import uuid4

import streamlit as st

st.set_page_config(page_title="Booking Lapangan", page_icon="🏟️")

# Ambil DATABASE_URL dari Secrets Streamlit (di laptop: dari .env).
try:
    url = st.secrets["DATABASE_URL"]
    os.environ["DATABASE_URL"] = url.replace("postgresql://", "postgresql+psycopg://", 1)
except (FileNotFoundError, KeyError):
    pass

try:
    import business_logic as logic
    import data_access
    from ai_evaluator import EvaluationService, MockAIEvaluator
    from presentation.laporan import laporan
    from resilience_engine import ResilientAIAdapter
    from schemas import BookingCreate
    from services import BookingFeedbackService

    lapangan = {x["id"]: x for x in logic.daftar_lapangan()}
except Exception as e:
    st.error(f"Gagal terhubung ke database ({type(e).__name__}). Periksa DATABASE_URL.")
    st.stop()


def jalankan(endpoint, aksi, pesan):
    """Jalankan aksi, catat ke audit log, lalu muat ulang halaman."""
    kode = 200
    try:
        aksi()
    except (logic.BusinessValidationError, ValueError) as e:
        kode = 409
        st.error(str(e))
    except Exception:
        kode = 500
        st.error("Terjadi kesalahan pada sistem.")
    data_access.tambah_audit({"ip_address": getattr(st.context, "ip_address", None) or "-",
                              "endpoint": endpoint, "status_code": kode})
    if kode == 200:
        st.session_state.pesan = pesan
        st.rerun()


def pilih_lapangan(label, key, awal=None):
    ids = list(lapangan)
    return st.selectbox(label, ids, index=ids.index(awal) if awal else 0, key=key,
                        format_func=lambda i: f"{lapangan[i]['nama']} - Rp{lapangan[i]['harga_per_jam']:,.0f}/jam")


@st.cache_resource
def ruang_chat():
    # Dipakai bersama oleh semua pengunjung; kosong lagi jika aplikasi dimulai ulang.
    return {"pesan": deque(maxlen=50), "otomatis": 0.0, "kunci": threading.Lock()}


def tambah_pesan(pengirim, teks):
    jam = datetime.now(timezone(timedelta(hours=8))).strftime("%H:%M:%S")  # WITA
    ruang_chat()["pesan"].append(f"[{jam}] {pengirim}: {teks}")


@st.fragment(run_every="5s")  # hanya bagian chat yang disegarkan
def chat():
    ruang = ruang_chat()
    nama = st.text_input("Nama Anda", "Pengunjung", max_chars=30, key="chat_nama")
    teks = st.chat_input("Ketik pesan...", max_chars=300)
    if teks:
        tambah_pesan(nama.strip() or "Pengunjung", teks)
    with ruang["kunci"]:
        sekarang = datetime.now().timestamp()
        if sekarang - ruang["otomatis"] >= 300:  # pesan otomatis tiap 5 menit
            ruang["otomatis"] = sekarang
            aktif = sum(b["status"] != "DIBATALKAN" for b in logic.daftar_booking())
            tambah_pesan("MONITORING", f"Booking aktif saat ini {aktif}")
    with st.container(height=300):
        for baris in list(ruang["pesan"]):
            st.text(baris)


st.title("Booking Lapangan Olahraga")
if "pesan" in st.session_state:
    st.success(st.session_state.pop("pesan"))

tab_booking, tab_kelola, tab_ulasan, tab_dashboard, tab_audit, tab_chat = st.tabs(
    ["Buat Booking", "Kelola Booking", "Ulasan AI", "Dashboard", "Audit Log", "Chat"])

with tab_booking:
    with st.form("baru"):
        nama = st.text_input("Nama pemesan", max_chars=100)
        lap = pilih_lapangan("Lapangan", "lap_baru")
        tanggal = st.date_input("Tanggal", min_value=date.today())
        mulai = st.time_input("Jam mulai", time(8, 0))
        selesai = st.time_input("Jam selesai", time(9, 0))
        if st.form_submit_button("Booking"):
            def buat():
                d = BookingCreate(nama_pemesan=nama.strip(), lapangan_id=lap, tanggal=tanggal,
                                  jam_mulai=mulai, jam_selesai=selesai)
                logic.buat_booking({"nama_pemesan": d.nama_pemesan, "lapangan_id": lap,
                                    "tanggal": tanggal.isoformat(), "jam_mulai": f"{mulai:%H:%M}",
                                    "jam_selesai": f"{selesai:%H:%M}"})
            jalankan("streamlit/booking", buat, "Booking berhasil dibuat.")

semua = {b["id"]: b for b in logic.daftar_booking()}


def label_booking(i):
    b = semua[i]
    return f"{b['nama_pemesan']} | {b['tanggal']} {b['jam_mulai']}-{b['jam_selesai']} | {b['status']}"


with tab_kelola:
    if not semua:
        st.info("Belum ada booking.")
    else:
        bid = st.selectbox("Pilih booking", list(semua), format_func=label_booking)
        b = semua[bid]
        st.write(f"**{lapangan[b['lapangan_id']]['nama']}**, total Rp{b['total_harga']:,.0f}")
        k1, k2, k3 = st.columns(3)
        if k1.button("Bayar simulasi", disabled=b["status"] != "MENUNGGU_PEMBAYARAN"):
            jalankan("streamlit/bayar", lambda: logic.proses_pembayaran(bid), "Pembayaran berhasil.")
        if k2.button("Batalkan", disabled=b["status"] == "DIBATALKAN"):
            jalankan("streamlit/batalkan", lambda: logic.batalkan_booking(bid), "Booking dibatalkan.")
        if k3.button("Hapus"):
            jalankan("streamlit/hapus", lambda: logic.hapus_booking(bid), "Booking dihapus.")
        with st.expander("Ubah jadwal"):
            with st.form("ubah"):
                lap2 = pilih_lapangan("Lapangan", f"lap_{bid}", b["lapangan_id"])
                tgl2 = st.date_input("Tanggal", date.fromisoformat(b["tanggal"]), key=f"t_{bid}")
                m2 = st.time_input("Jam mulai", time.fromisoformat(b["jam_mulai"]), key=f"m_{bid}")
                s2 = st.time_input("Jam selesai", time.fromisoformat(b["jam_selesai"]), key=f"s_{bid}")
                if st.form_submit_button("Simpan"):
                    jadwal = {"lapangan_id": lap2, "tanggal": tgl2.isoformat(),
                              "jam_mulai": f"{m2:%H:%M}", "jam_selesai": f"{s2:%H:%M}"}
                    jalankan("streamlit/ubah", lambda: logic.ubah_booking(bid, jadwal), "Jadwal diubah.")

with tab_ulasan:
    if not semua:
        st.info("Buat booking dulu untuk memberi ulasan.")
    else:
        uid = st.selectbox("Booking", list(semua), format_func=label_booking, key="ulasan_id")
        teks = st.text_area("Ulasan (minimal 5 karakter)")
        if st.button("Analisis"):
            if len(teks.strip()) < 5:
                st.error("Ulasan minimal 5 karakter.")
            else:
                hasil = BookingFeedbackService(ResilientAIAdapter()).proses_feedback(uid, teks)
                data_access.tambah_feedback({"id": str(uuid4()), "teks_feedback": teks, **hasil})
                st.json(hasil["hasil_ai"])
                st.json(EvaluationService(MockAIEvaluator()).nilai(teks).model_dump())

with tab_dashboard:
    data = laporan()
    k1, k2 = st.columns(2)
    k1.metric("Total booking", data["total_booking"])
    k2.metric("Pendapatan", f"Rp{data['pendapatan']:,.0f}")
    for judul, isi in (("Per status", data["per_status"]), ("Booking aktif per lapangan", data["per_lapangan"])):
        st.subheader(judul)
        st.table([{"Nama": k, "Jumlah": v} for k, v in isi.items()])

with tab_audit:
    # Alamat IP sengaja tidak ditampilkan karena halaman ini publik.
    st.dataframe([{"waktu": x["waktu"], "endpoint": x["endpoint"], "status": x["status_code"]}
                  for x in data_access.ambil_audit()])

with tab_chat:
    chat()