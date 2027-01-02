# ReQup — DESIGN.md

Kontrak tampilan singkat untuk halaman landing dan dashboard.

## Palet
- **Terang**: ground `#ffffff`, surface/ground-alt `#f7f6f6`, ink `#201f20`, ink-2 `#494949`, ink-3 `#606060`, hairline `#e0e0df`, inverse `#141314` / inverse-ink `#fcfcfd`.
- **Gelap**: ground `#0e0f12`, surface `#15171c`, ink `#f2f3f5`, ink-2 `#c2c6ce`, ink-3 `#9aa0ab`, hairline `#2a2d35`, inverse `#1b1d22` / inverse-ink `#fcfcfd`.
- **Aksen**: `#2e5bff` untuk fill tombol utama dan satu peran data (batang); teks aksen `#9db0ff` di mode gelap.
- **Semantik**: pos `#0b7a53` / `#4ade9a`, neg `#b42318` / `#fb8a8a`.
- Mode mengikuti `localStorage.requp_theme`, fallback ke `prefers-color-scheme`; toggle di header dan dashboard.

## Tipografi
- Satu keluarga: **Host Grotesk** (400/500/600/700), display 48px desktop / 36px mobile weight 500, body 16px weight 400, leading longgar, tracking rapat untuk display.

## Bentuk & jarak
- Container 1200px, margin halaman 24px; padding band 96/64px desktop, 64/48px mobile.
- Sudut: surface/kartu `8–16px`, kontrol & tombol pill (`9999px`). Kartu datar dengan border hairline; tidak ada divider dekoratif.
- Satu latar halaman; kedalaman dari border tipis, bukan bayangan berat. Mode gelap memakai token yang sama, bukan invert mentah.

## Ikonografi & media
- Mockup UI produk direkonstruksi dengan elemen HTML nyata (bukan screenshot), dibingkai seperti layar aplikasi; data yang ditampilkan diberi label contoh.
- Tesimoni dan angka adalah ilustrasi yang diberi keterangan jujur; tidak ada foto atau angka pengguna fiktif yang diklaim nyata.
- Fokus keyboard terlihat (`outline` aksen 2px), `prefers-reduced-motion` dimatikan.
