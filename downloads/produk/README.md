# Paket ZIP produk VSP

Unggah satu file ZIP untuk setiap halaman produk dengan nama file yang **sama persis dengan slug folder produk**.

Contoh:
- Halaman: `produk/vector-cutting-sticker-sandblast-0001/index.html`
- ZIP: `downloads/produk/vector-cutting-sticker-sandblast-0001.zip`

Setiap ZIP harus berisi file yang benar-benar tersedia: AI, CDR, SVG, EPS, DXF, PDF, dan PNG. Setelah ZIP diunggah ke branch `main`, GitHub Actions akan mencocokkan nama ZIP dan menampilkan tombol download pada halaman produk terkait secara otomatis.

Jangan unggah file ZIP dengan nama acak atau nama yang tidak cocok dengan slug halaman produk.
