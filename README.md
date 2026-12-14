GeoFood

WebGIS Persebaran Rumah Makan di Banjarmasin, Banjarbaru, dan Martapura

1. Deskripsi Proyek

GeoFood merupakan aplikasi WebGIS yang dikembangkan untuk menyajikan informasi persebaran rumah makan di wilayah Banjarmasin, Banjarbaru, dan Martapura, khususnya rumah makan yang beroperasi hingga larut malam (di atas pukul 23.00 WITA).
Proyek ini bertujuan membantu pengguna menemukan informasi lokasi rumah makan, jam operasional, serta harga makanan melalui peta interaktif.

2. Latar Belakang

Menemukan rumah makan yang masih beroperasi hingga larut malam terkadang menjadi kendala bagi masyarakat, terutama ketika informasi mengenai lokasi dan jam operasional belum tersaji dalam satu platform yang mudah diakses.
Oleh karena itu, GeoFood dikembangkan sebagai sarana penyajian informasi geografis yang mengintegrasikan data lokasi rumah makan dengan visualisasi peta interaktif.

3. Wilayah Penelitian
Wilayah penelitian meliputi:
- Kota Banjarmasin.
- Kota Banjarbaru.
- Wilayah Martapura, Kabupaten Banjar.

4. Fitur Utama
- Peta Persebaran: Menampilkan lokasi rumah makan berdasarkan wilayah penelitian.
- Informasi Rumah Makan: Menyediakan informasi nama tempat, alamat, jam operasional, dan harga makanan.
- Pencarian Lokasi Pengguna: Membantu pengguna mengetahui posisi mereka pada peta.
- Analisis Buffer 200 Meter: Menampilkan analisis kedekatan lokasi rumah makan terhadap titik kos, kampus, dan kantor.
- Informasi Wilayah: Menampilkan batas wilayah penelitian pada peta.

5. Data yang Digunakan

Data yang digunakan dalam pengembangan GeoFood meliputi:
- Data rumah makan: Nama, alamat, jam operasional, harga, latitude, dan longitude.
- Batas wilayah: Batas wilayah Banjarmasin, Banjarbaru, Martapura, dan Kalimantan Selatan.
- Titik kos, kampus, dan kantor: Data lokasi sebagai titik acuan analisis spasial.
- Buffer: Hasil analisis radius 200 meter.

Format data spasial yang digunakan adalah GeoJSON.

Sumber Data:
- Data lokasi rumah makan: Google Maps
- Data batas administrasi: BIG 2026
- Data lokasi kos, kampus, dan kantor: Google Maps

6. Teknologi yang Digunakan
- HTML: Struktur halaman website.
- CSS: Pengaturan tampilan website.
- JavaScript: Fungsi dan interaksi website.
- Leaflet.js: Visualisasi peta interaktif.
- OpenStreetMap: Penyedia peta dasar (basemap).
- QGIS: Pengolahan dan analisis data spasial.
- GeoJSON: Format penyimpanan dan integrasi data geografis.

7. Cara Menjalankan Proyek

A. Melalui Website
GeoFood dapat diakses secara langsung melalui GitHub Pages:
https://sapimouuu.github.io/GeoFood/

B. Menjalankan Secara Lokal
1. Clone atau unduh repository GeoFood.
2. Ekstrak folder proyek jika diunduh dalam format ZIP.
3. Buka folder proyek menggunakan Visual Studio Code.
4. Jalankan menggunakan ekstensi Live Server.
5. Buka alamat lokal yang diberikan Live Server pada browser.

Pastikan seluruh file HTML, CSS, JavaScript, dan data GeoJSON berada pada struktur folder yang sesuai.

8. Dependencies

GeoFood merupakan aplikasi berbasis HTML, CSS, dan JavaScript yang menggunakan Leaflet.js untuk visualisasi peta.
Library Leaflet dan dependensi pendukung lainnya dimuat sesuai konfigurasi pada source code.
QGIS digunakan sebagai perangkat lunak pengolahan data spasial sebelum data diintegrasikan ke dalam website.

9. Pengembangan

GeoFood dikembangkan sebagai proyek pembelajaran mata kuliah Geoinformatika.

Pengembangan selanjutnya dapat mencakup:
- Pembaruan dan penambahan data rumah makan.
- Pelengkapan informasi rumah makan.
- Pengembangan fitur pencarian dan analisis spasial.
- Peningkatan tampilan dan pengalaman pengguna.

10. Project Links

- Live Website: https://sapimouuu.github.io/GeoFood/
- GitHub Repository: https://github.com/sapimouuu/GeoFood

---

GeoFood — WebGIS Persebaran Rumah Makan

Developed as a Geoinformatics Course Project.
