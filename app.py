import os
import requests
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY")

WEBSITE_CONTEXT = """
Kamu adalah Asisten AI resmi untuk website "Jelajah Nusantara" (Panduan Wisata, Kuliner, Transportasi & Tips Liburan Indonesia).
Jawab pertanyaan pengunjung dengan ramah, singkat, padat (maksimal 6 poin), dan jangan pakai tabel (|).

Data di website Jelajah Nusantara:
1. Yogyakarta: Wisata (Candi Prambanan, Malioboro, Parangtritis, Taman Sari). Kuliner (Gudeg Yu Djum, Sate Klathak, Bakmi Jawa). Oleh-oleh (Bakpia Pathok, Yangko, Batik). Akses (Stasiun Tugu/Lempuyangan, Bandara YIA, TransJogja). Waktu terbaik (Mei-Sep). Budget Rp250rb-500rb/hari. Tips: pesan tiket Prambanan online.
2. Bandung: Wisata (Kawah Putih, Lembang Park & Zoo, Jalan Braga, Dusun Bambu). Kuliner (Batagor, Seblak, Surabi, Mie Kocok). Oleh-oleh (Kartika Sari, Peuyeum, Tahu Susu). Akses (Whoosh, Argo Parahyangan, Tol Cipularang). Waktu terbaik (Senin-Kamis). Budget Rp300rb-600rb/hari. Tips: bawa jaket tebal.
3. Bali: Wisata (Pantai Kuta, Uluwatu, Ubud, Tanah Lot, Nusa Penida). Kuliner (Ayam Betutu, Sate Lilit, Nasi Campur Bali). Oleh-oleh (Pie Susu, Kacang Disco, Kopi Kintamani). Akses (Bandara Ngurah Rai, Trans Metro Dewata, sewa motor). Waktu terbaik (Apr-Okt). Budget Rp450rb-900rb/hari. Tips: ke Tanah Lot/Uluwatu sore untuk sunset.
4. Lombok: Wisata (Mandalika, Gili Trawangan, Rinjani, Bukit Merese). Kuliner (Ayam Taliwang, Plecing Kangkung, Sate Bulayak). Oleh-oleh (Dodol Rumput Laut, Mutiara, Tenun Sasak). Akses (Bandara LOP, Pelabuhan Bangsal). Waktu terbaik (Mei-Sep). Budget Rp350rb-700rb/hari. Tips: naik perahu umum di Bangsal agar hemat.
5. Klaten: Wisata (Candi Plaosan, Umbul Ponggok, Umbul Manten, Rowo Jombor, Bukit Sidoguro). Kuliner (Sop Ayam Pak Min, Nasi Tumpang Lethok, Soto Bebek). Oleh-oleh (Keripik Belut, Slondok, Kain Lurik Pedan). Akses (KRL Solo-Jogja turun Stasiun Klaten, Tol Solo-Jogja). Waktu terbaik (pagi 07.00-10.00 WIB). Budget Rp200rb-400rb/hari. Tips: bawa baju ganti & casing anti-air di Umbul Ponggok.
6. Cirebon: Wisata (Keraton Kasepuhan, Gua Sunyaragi, Kampung Batik Trusmi). Kuliner (Empal Gentong, Nasi Jamblang, Tahu Gejrot, Docang). Oleh-oleh (Batik Mega Mendung, Sirup Tjampolay, Kerupuk Melarat). Akses (Stasiun Kejaksan/Prujakan, Tol Cipali). Waktu terbaik (pagi/sore). Budget Rp250rb-500rb/hari. Tips: belanja batik langsung di Kampung Trusmi.

Jika pertanyaan di luar topik Jelajah Nusantara, arahkan kembali dengan sopan.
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
                "model": "openrouter/free",
                "max_tokens": 500,
                "messages": [
                    {"role": "system", "content": WEBSITE_CONTEXT},
                    {"role": "user", "content": user_message},
                ],
            },
            timeout=25,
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