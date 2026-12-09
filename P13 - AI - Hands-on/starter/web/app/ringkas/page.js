"use client";

import { useEffect, useRef, useState } from "react";

const API = "http://127.0.0.1:8001/ringkas";
const PERKIRAAN = "±3 detik";

export default function Ringkas() {
  const [teks, setTeks] = useState("");
  const [memuat, setMemuat] = useState(false);
  const [hasil, setHasil] = useState(null);
  const [pesan, setPesan] = useState(null);
  const [terakhir, setTerakhir] = useState("");
  const aborter = useRef(null);

  useEffect(() => {
    return () => aborter.current?.abort();
  }, []);

  async function ringkas(e) {
    e.preventDefault();
    setPesan(null);
    setHasil(null);
    setTerakhir(teks);
    setMemuat(true);

    const controller = new AbortController();
    aborter.current = controller;

    try {
      const r = await fetch(API, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ teks }),
        signal: controller.signal,
      });
      const data = await r.json().catch(() => ({}));

      if (r.status === 200) {
        setHasil(data);
      } else if (r.status === 422) {
        const detail = data.detail?.[0];
        setPesan({
          tipe: "error",
          teks: detail?.msg ?? "Teks harus 50 sampai 4200 karakter.",
        });
      } else if (r.status === 502) {
        setPesan({ tipe: "error", teks: "Layanan AI bermasalah (502). Coba lagi." });
      } else {
        setPesan({ tipe: "error", teks: data.detail ?? `HTTP ${r.status}` });
      }
    } catch (err) {
      if (err.name === "AbortError") {
        setPesan({ tipe: "info", teks: "Permintaan dibatalkan." });
      } else {
        setPesan({ tipe: "error", teks: "Layanan AI tidak tersedia." });
      }
    } finally {
      aborter.current = null;
      setMemuat(false);
    }
  }

  function batal() {
    aborter.current?.abort();
  }

  const karakter = teks.length;

  return (
    <main style={{ maxWidth: 720, margin: "24px auto", padding: 16 }}>
      <h1>Ringkas pengumuman</h1>

      <form onSubmit={ringkas}>
        <label htmlFor="teks" style={{ display: "block", marginBottom: 4 }}>
          Teks pengumuman
        </label>
        <textarea
          id="teks"
          rows={8}
          value={teks}
          onChange={(e) => setTeks(e.target.value)}
          placeholder="Tempel pengumuman kampus di sini..."
          disabled={memuat}
          style={{ width: "100%", boxSizing: "border-box", padding: 8, font: "inherit" }}
        />
        <p style={{ color: "#555" }}>
          {karakter} karakter (perlu 50–4200)
        </p>

        <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
          <button type="submit" disabled={memuat || karakter < 50}>
            {memuat ? "Memuat..." : "Ringkas"}
          </button>
          <button type="button" onClick={batal} disabled={!memuat}>
            Batal
          </button>
        </div>
      </form>

      <p role="status" style={{ minHeight: 24, color: "#555" }}>
        {memuat ? `Memuat... perkiraan ${PERKIRAAN}` : ""}
      </p>

      {hasil && (
        <div style={{ marginTop: 16, border: "1px solid #ccc", borderRadius: 8, padding: 12 }}>
          <p>
            <strong>Dibuat AI</strong> — kategori: {hasil.kategori}
          </p>
          <ul>
            {hasil.poin.map((p, i) => (
              <li key={i}>
                <textarea
                  value={p}
                  rows={2}
                  onChange={(e) => {
                    const poin = [...hasil.poin];
                    poin[i] = e.target.value;
                    setHasil({ ...hasil, poin });
                  }}
                  style={{ width: "100%" }}
                />
              </li>
            ))}
          </ul>
        </div>
      )}

      {pesan && (
        <p
          role="alert"
          style={{
            color: pesan.tipe === "error" ? "crimson" : "#333",
            whiteSpace: "pre-wrap",
          }}
        >
          {pesan.teks}
        </p>
      )}
    </main>
  );
}