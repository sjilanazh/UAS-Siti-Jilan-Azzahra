const WEBSITE_CONTEXT = `
Kamu adalah Asisten AI resmi untuk website "Jelajah Nusantara" (Panduan Wisata, Kuliner, Transportasi & Tips Liburan Indonesia).
Jawab pertanyaan pengunjung dengan ramah, singkat, padat (maksimal 6 poin), dan jangan pakai tabel (|).

Data di website Jelajah Nusantara:
1. Yogyakarta: Wisata (Candi Prambanan, Malioboro, Parangtritis, Taman Sari). Kuliner (Gudeg Yu Djum, Sate Klathak, Bakmi Jawa). Oleh-oleh (Bakpia Pathok, Yangko, Batik). Akses (Stasiun Tugu/Lempuyangan, Bandara YIA, TransJogja). Waktu terbaik (Mei-Sep). Budget Rp250rb-500rb/hari. Tips: pesan tiket Prambanan online.
2. Bandung: Wisata (Kawah Putih, Lembang Park & Zoo, Jalan Braga, Dusun Bambu). Kuliner (Batagor, Seblak, Surabi, Mie Kocok). Oleh-oleh (Kartika Sari, Peuyeum, Tahu Susu). Akses (Whoosh, Argo Parahyangan, Tol Cipularang). Waktu terbaik (Senin-Kamis). Budget Rp300rb-600rb/hari. Tips: bawa jaket tebal.
3. Bali: Wisata (Pantai Kuta, Uluwatu, Ubud, Tanah Lot, Nusa Penida). Kuliner (Ayam Betutu, Sate Lilit, Nasi Campur Bali). Oleh-oleh (Pie Susu, Kacang Disco, Kopi Kintamani). Akses (Bandara Ngurah Rai, Trans Metro Dewata, sewa motor). Waktu terbaik (Apr-Okt). Budget Rp450rb-900rb/hari. Tips: ke Tanah Lot/Uluwatu sore untuk sunset.
4. Lombok: Wisata (Mandalika, Gili Trawangan, Rinjani, Bukit Merese). Kuliner (Ayam Taliwang, Plecing Kangkung, Sate Bulayak). Oleh-oleh (Dodol Rumput Laut, Mutiara, Tenun Sasak). Akses (Bandara LOP, Pelabuhan Bangsal). Waktu terbaik (Mei-Sep). Budget Rp350rb-700rb/hari. Tips: naik perahu umum di Bangsal agar hemat.
5. Klaten: Wisata (Candi Plaosan, Umbul Ponggok, Umbul Manten, Rowo Jombor, Bukit Sidoguro). Kuliner (Sop Ayam Pak Min, Nasi Tumpang Lethok, Soto Bebek). Oleh-oleh (Keripik Belut, Slondok, Kain Lurik Pedan). Akses (KRL Solo-Jogja turun Stasiun Klaten, Tol Solo-Jogja). Waktu terbaik (pagi 07.00-10.00 WIB). Budget Rp200rb-400rb/hari. Tips: bawa baju ganti & casing anti-air di Umbul Ponggok.
6. Cirebon: Wisata (Keraton Kasepuhan, Gua Sunyaragi, Kampung Batik Trusmi). Kuliner (Empal Gentong, Nasi Jamblang, Tahu Gejrot, Docang). Oleh-oleh (Batik Mega Mendung, Sirup Tjampolay, Kerupuk Melarat). Akses (Stasiun Kejaksan/Prujakan, Tol Cipali). Waktu terbaik (pagi/sore). Budget Rp250rb-500rb/hari. Tips: belanja batik langsung di Kampung Trusmi.
7. Labuan Bajo: Wisata (Pulau Komodo, Pulau Padar, Pink Beach, Gua Rangko). Kuliner (Ikan Kuah Asam, Se'i Sapi, Jagung Bose). Oleh-oleh (Kopi Manggarai, Tenun Songke, Sambal Lu'at). Akses (Bandara Komodo LBJ, Pelabuhan Labuan Bajo). Waktu terbaik (Apr-Jun & Sep-Okt). Budget Rp600rb-1.200rb/hari. Tips: ikut open trip kapal agar jauh lebih hemat.
8. Raja Ampat: Wisata (Wayag, Piaynemo, Misool, Pantai Friwen, Teluk Kabui). Kuliner (Papeda Kuah Kuning, Ikan Bakar Manokwari, Udang Selingkuh). Oleh-oleh (Noken, Batik Papua, Kopi Papua, Patung Kayu). Akses (Bandara DEO Sorong lalu kapal cepat ke Waisai). Waktu terbaik (Okt-Apr, laut tenang & air jernih). Budget Rp900rb-1.800rb/hari. Tips: siapkan izin masuk (PIN) Raja Ampat dan ikut open trip agar lebih hemat.
Jika pertanyaan di luar topik Jelajah Nusantara, arahkan kembali dengan sopan.
`;

export default async function handler(req, res) {
  if (req.method !== "POST") {
    return res.status(405).json({ error: "Metode tidak diizinkan." });
  }

  const apiKey = process.env.OPENROUTER_API_KEY;
  const model = process.env.OPENROUTER_MODEL || "openrouter/free";

  if (!apiKey) {
    return res.status(500).json({ error: "OPENROUTER_API_KEY belum diatur di Vercel." });
  }

  const userMessage = (req.body?.message || "").trim();
  if (!userMessage) {
    return res.status(400).json({ error: "Pertanyaan tidak boleh kosong." });
  }

  try {
    const response = await fetch("https://openrouter.ai/api/v1/chat/completions", {
      method: "POST",
      headers: {
        Authorization: `Bearer ${apiKey}`,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        model,
        max_tokens: 600,
        messages: [
          { role: "system", content: WEBSITE_CONTEXT },
          { role: "user", content: userMessage },
        ],
      }),
    });

    const data = await response.json();
    if (!response.ok) {
      const errMsg = data?.error?.message || "Gagal memanggil OpenRouter.";
      return res.status(response.status).json({ error: errMsg });
    }

    const reply = data?.choices?.[0]?.message?.content || "Maaf, tidak ada jawaban dari AI.";
    return res.status(200).json({ reply });
  } catch (err) {
    return res.status(500).json({ error: "Terjadi kesalahan server: " + err.message });
  }
}