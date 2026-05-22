import os
import requests
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# Mengambil URL API backend dari environment variable
# Default ke http://api:8080 jika tidak diset
API_URL = os.environ.get('API_URL', 'http://api:8080')

@app.route('/', methods=['GET'])
def index():
    daftar_barang = []
    error_message = None
    try:
        # Mengambil data dari backend API
        response = requests.get(f"{API_URL}/barang", timeout=5)
        if response.status_code == 200:
            daftar_barang = response.json()
        else:
            error_message = f"Gagal mengambil data dari API: Status {response.status_code}"
    except requests.exceptions.RequestException as e:
        error_message = f"Tidak dapat terhubung ke backend API: {str(e)}"
        
    return render_template('index.html', daftar_barang=daftar_barang, error=error_message)

@app.route('/tambah', methods=['POST'])
def tambah_barang():
    nama = request.form.get('nama')
    harga = request.form.get('harga')
    
    if nama and harga:
        try:
            # Mengirimkan data barang baru ke backend API
            payload = {
                'nama': nama,
                'harga': int(harga)
            }
            response = requests.post(f"{API_URL}/barang", json=payload, timeout=5)
            if response.status_code != 201:
                print(f"Gagal menambahkan barang: {response.text}")
        except Exception as e:
            print(f"Error saat menghubungi API: {str(e)}")
            
    # Redirect kembali ke halaman utama untuk menyegarkan data
    return redirect(url_for('index'))

if __name__ == '__main__':
    # Jalankan Flask app pada host 0.0.0.0 dan port 5000
    app.run(host='0.0.0.0', port=5000)
