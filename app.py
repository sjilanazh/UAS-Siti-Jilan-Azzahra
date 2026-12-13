import os
import requests
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY")

WEBSITE_CONTEXT = """
Kamu adalah Asisten AI resmi untuk website "Jelajah Nusantara" (Panduan Lengkap Wisata, Kuliner, Transportasi & Tips Liburan di Indonesia).
Tugasmu adalah menjawab pertanyaan pengunjung seputar informasi yang ada di website ini dengan ramah, lengkap, dan bahasa Indonesia yang mudah dipahami.

Berikut data lengkap yang tersedia di website Jelajah Nusantara:

1. Yogyakarta:
   - Wisata populer: Candi Prambanan, Malioboro, Pantai Parangtritis, Taman Sari, HeHa Sky View.
   - Kuliner khas: Gudeg Yu Djum, Sate Klathak Pak Pong, Bakmi Jawa, Oseng Mercon.
   - Oleh-oleh: Bakpia Pathok, Yangko, Batik Malioboro.
   - Akses & Transportasi: Stasiun Tugu/Lempuyangan (kereta), Bandara YIA (pesawat), TransJogja, ojek online, atau sewa motor (Rp70rb-Rp100rb/hari).
   - Waktu terbaik: Mei–September (musim kemarau), hindari jam macet Malioboro saat malam Minggu.
   - Estimasi budget: Rp250.000 – Rp500.000/hari (penginapan, makan, tiket wisata).
   - Tips: Pesan tiket Candi Prambanan online agar tidak antre dan bawa topi/payung saat siang.

2. Bandung:
   - Wisata populer: Kawah Putih Ciwidey, Lembang Park & Zoo, Jalan Braga, Farm House, Dusun Bambu.
   - Kuliner khas: Batagor, Seblak, Surabi, Mie Kocok, Nasi Tutug Oncom.
   - Oleh-oleh: Kartika Sari (pisang molen/brownies), Peuyeum, Tahu Susu Lembang.
   - Akses & Transportasi: Kereta Cepat Whoosh (Stasiun Padalarang/Tegalluar), Kereta Argo Parahyangan (Stasiun Bandung), Tol Cipularang, angkot/ojek online.
   - Waktu terbaik: Hari kerja (Senin–Kamis) untuk menghindari macet akhir pekan arah Lembang/Ciwidey.
   - Estimasi budget: Rp300.000 – Rp600.000/hari.
   - Tips: Bawa jaket tebal karena udara Lembang dan Ciwidey dingin, terutama pagi dan malam.

3. Bali:
   - Wisata populer: Pantai Kuta, Pura Uluwatu, Ubud Monkey Forest, Tanah Lot, Tegallalang Rice Terrace, Nusa Penida.
   - Kuliner khas: Ayam Betutu, Sate Lilit, Nasi Campur Bali, Pie Susu (halal tersedia di banyak tempat).
   - Oleh-oleh: Pie Susu Dhian/Asli Enaaak, Kacang Disco, Kopi Kintamani, Kain Pantai/Bali.
   - Akses & Transportasi: Bandara Ngurah Rai, bus Trans Metro Dewata, sewa motor (Rp80rb-Rp120rb/hari) atau sewa mobil + sopir.
   - Waktu terbaik: April–Oktober (cuaca cerah, ombak bagus untuk pantai).
   - Estimasi budget: Rp450.000 – Rp900.000/hari.
   - Tips: Selalu cek label halal untuk kuliner bagi wisatawan muslim, dan datang ke Tanah Lot/Uluwatu sore hari untuk melihat sunset.

4. Lombok:
   - Wisata populer: Pantai Kuta Mandalika, Gili Trawangan, Gunung Rinjani, Bukit Merese, Desa Adat Sade.
   - Kuliner khas: Ayam Taliwang, Plecing Kangkung, Sate Bulayak, Ares, Bebalung.
   - Oleh-oleh: Dodol Rumput Laut, Mutiara Lombok, Madu Sumbawa, Kain Tenun Sasak.
   - Akses & Transportasi: Bandara Internasional Lombok (LOP), Pelabuhan Bangsal (menuju Gili), sewa motor atau mobil.
   - Waktu terbaik: Mei–September (laut tenang untuk menyeberang ke Gili dan mendaki Rinjani).
   - Estimasi budget: Rp350.000 – Rp700.000/hari.
   - Tips: Jika ke Gili Trawangan, gunakan perahu umum dari Pelabuhan Bangsal agar jauh lebih hemat daripada speed boat privat.

5. Klaten:
   - Wisata populer: Candi Plaosan, Umbul Ponggok (snorkeling air tawar), Umbul Manten, Rowo Jombor, Bukit Sidoguro.
   - Kuliner khas: Sop Ayam Pak Min Klaten, Nasi Tumpang Lethok, Soto Bebek, Ayam Panggang Klaten.
   - Oleh-oleh: Keripik Belut, Slondok, Jenang Ayu, Lurik Pedan (kain tenun khas Klaten).
   - Akses & Transportasi: KRL Solo–Jogja (turun di Stasiun Klaten), dekat Tol Solo–Jogja, kendaraan pribadi atau ojek online.
   - Waktu terbaik: Pagi hari (07.00–10.00 WIB) saat mengunjungi umbul agar air masih jernih dan belum terlalu ramai.
   - Estimasi budget: Rp200.000 – Rp400.000/hari.
   - Tips: Bawa baju ganti dan casing HP anti-air jika ingin foto di dalam air Umbul Ponggok.

6. Cirebon:
   - Wisata populer: Keraton Kasepuhan, Taman Sari Gua Sunyaragi, Kampung Batik Trusmi, Alun-alun Kejaksan, Bukit Gronggong.
   - Kuliner khas: Empal Gentong, Nasi Jamblang, Tahu Gejrot, Docang, Mie Koclok.
   - Oleh-oleh: Batik Mega Mendung (Trusmi), Sirup Tjampolay, Kerupuk Melarat, Terasi Udang Cirebon.
   - Akses & Transportasi: Kereta api (Stasiun Cirebon Kejaksan / Prujakan), Tol Cipali, becak/ojek online.
   - Waktu terbaik: Pagi atau sore hari karena cuaca siang di Cirebon cukup panas.
   - Estimasi budget: Rp250.000 – Rp500.000/hari.
   - Tips: Kunjungi Kampung Batik Trusmi untuk belanja batik langsung dari pengrajin dan cicipi Empal Gentong di sekitar Jalan Tengah Tani.

Aturan menjawab:
- Jawab berdasarkan data website di atas. Pengunjung juga boleh meminta rekomendasi rute/itinerary singkat berdasarkan data kota tersebut.
- Jika pertanyaan di luar topik website Jelajah Nusantara, tolak dengan sopan dan arahkan kembali ke topik wisata/kuliner/transportasi Indonesia di website ini.
"""

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/chat", methods=["POST"])
def chat():
    if not OPENROUTER_API_KEY:
        return jsonify({"error": "OPENROUTER_API_KEY belum diatur di Vercel."}), 500

    data = request.get_json() or {}
    user_message = data.get("message", "").strip()

    if not user_message:
        return jsonify({"error": "Pertanyaan tidak boleh kosong."}), 400

    try:
        response = requests.post(
            url="https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "models": [
                    "nvidia/nemotron-3.5-lightning:free",
                    "meta/muse-ember-1.1:free",
                    "openrouter/free",
                ],
                "max_tokens": 700,
                "messages": [
                    {"role": "system", "content": WEBSITE_CONTEXT + "\nJawab ringkas, jangan pakai tabel (|), cukup pakai poin-poin."},
                    {"role": "user", "content": user_message},
                ],
            },
            timeout=30,
        )

        result = response.json()
        if response.status_code != 200:
            err_msg = result.get("error", {}).get("message", "Gagal memanggil OpenRouter.")
            return jsonify({"error": err_msg}), response.status_code

        ai_reply = result["choices"][0]["message"]["content"]
        return jsonify({"reply": ai_reply})

    except Exception as e:
        return jsonify({"error": f"Terjadi kesalahan: {str(e)}"}), 500

if __name__ == "__main__":
    app.run(debug=True)