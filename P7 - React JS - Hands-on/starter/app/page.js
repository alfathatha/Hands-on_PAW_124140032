"use client";

import { useEffect, useState } from "react";

const API = "http://127.0.0.1:8000/matkul";

export default function Beranda() {
  const [matkul, setMatkul] = useState([]);
  const [status, setStatus] = useState("memuat");
  const [kode, setKode] = useState("");
  const [nama, setNama] = useState("");
  const [sks, setSks] = useState("3");
  const [pesan, setPesan] = useState(null);
  const [errorField, setErrorField] = useState(null);

  async function muatMatkul() {
    try {
      const r = await fetch(API);
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      const data = await r.json();
      setMatkul(data);
      setStatus("ok");
    } catch (e) {
      setStatus("gagal");
    }
  }

  useEffect(() => {
    muatMatkul();
  }, []);

  async function tambah(e) {
    e.preventDefault();
    setPesan(null);
    setErrorField(null);
    try {
      const r = await fetch(API, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ kode, nama, sks: Number(sks) }),
      });
      const data = await r.json();
      if (r.status === 201) {
        setPesan({ tipe: "ok", teks: `Berhasil menambah ${data.nama}` });
        setKode("");
        setNama("");
        setSks("3");
        muatMatkul();
        return;
      }
      if (r.status === 422) {
        const detail = data.detail?.[0];
        const fieldName = detail?.loc?.[detail.loc.length - 1];
        setErrorField({ field: fieldName, msg: detail?.msg ?? "Data tidak valid" });
        setPesan({ tipe: "error", teks: detail?.msg ?? "Data tidak valid" });
        return;
      }
      setPesan({ tipe: "error", teks: data.detail ?? `Gagal (HTTP ${r.status})` });
    } catch (err) {
      setPesan({ tipe: "error", teks: "Tidak bisa terhubung ke API" });
    }
  }

  return (
    <main style={{ padding: 24, fontFamily: "sans-serif" }}>
      <h1>Mata kuliah</h1>

      {status === "memuat" && <p>Memuat...</p>}
      {status === "gagal" && <p>Gagal mengambil data dari API.</p>}
      {status === "ok" && (
        <ul>
          {matkul.map((m) => (
            <li key={m.kode}>
              {m.kode} — {m.nama} ({m.sks} SKS)
            </li>
          ))}
        </ul>
      )}

      <h2>Tambah mata kuliah</h2>
      <form onSubmit={tambah}>
        <div>
          <label>
            Kode: <input value={kode} onChange={(e) => setKode(e.target.value)} placeholder="IF25-00000" />
          </label>
          {errorField?.field === "kode" && (
            <span style={{ color: "crimson" }}> {errorField.msg}</span>
          )}
        </div>
        <div>
          <label>
            Nama: <input value={nama} onChange={(e) => setNama(e.target.value)} />
          </label>
          {errorField?.field === "nama" && (
            <span style={{ color: "crimson" }}> {errorField.msg}</span>
          )}
        </div>
        <div>
          <label>
            SKS: <input value={sks} onChange={(e) => setSks(e.target.value)} />
          </label>
          {errorField?.field === "sks" && (
            <span style={{ color: "crimson" }}> {errorField.msg}</span>
          )}
        </div>
        <button type="submit">Tambah</button>
      </form>

      {pesan && (
        <p style={{ color: pesan.tipe === "ok" ? "green" : "crimson" }}>
          {pesan.teks}
        </p>
      )}
    </main>
  );
}
