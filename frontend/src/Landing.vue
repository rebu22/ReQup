<script setup>
import ThemeToggle from './ThemeToggle.vue'

const sampleTx = [
  { merchant: 'Kopi Kenangan', meta: 'Hari ini, 14.32 · Makanan & Minuman', amount: '-Rp 18.000', type: 'out' },
  { merchant: 'Budi Santoso', meta: 'Hari ini, 11.05 · Pemasukan', amount: '+Rp 250.000', type: 'in' },
  { merchant: 'Gojek', meta: 'Kemarin, 19.20 · Transportasi', amount: '-Rp 23.000', type: 'out' },
  { merchant: 'Indomaret', meta: '28 Des, 20.14 · Belanja', amount: '-Rp 47.500', type: 'out' },
]

const categories = [
  { name: 'Makanan & Minuman', pct: 42, total: 'Rp 612.000' },
  { name: 'Transportasi', pct: 28, total: 'Rp 408.000' },
  { name: 'Belanja', pct: 18, total: 'Rp 262.000' },
  { name: 'Tagihan', pct: 12, total: 'Rp 175.000' },
]

const faqs = [
  {
    q: 'Apakah ReQup bisa membaca notifikasi GoPay otomatis?',
    a: 'Tidak. iOS tidak mengizinkan aplikasi atau web app membaca notifikasi aplikasi lain. ReQup memakai jalur yang diizinkan: screenshot struk yang di-OCR lewat Shortcut iPhone.',
  },
  {
    q: 'Bagaimana transaksi masuk ke aplikasi?',
    a: 'Tiga cara: Back Tap 2x untuk screenshot struk GoPay, Scan Struk dari galeri, atau tambah manual untuk pemasukan di luar GoPay seperti transfer bank.',
  },
  {
    q: 'Kenapa saya perlu memasukkan API token?',
    a: 'Supaya hanya kamu yang bisa membaca dan menulis transaksi. Token disimpan di perangkatmu dan dikirim sebagai header Authorization ke API.',
  },
  {
    q: 'Apakah bisa mencatat pemasukan dari bank lain?',
    a: 'Bisa. Sumber transaksi tidak terikat GoPay. Screenshot detail transaksi bank bisa di-OCR, atau catat manual dengan kategori Pemasukan.',
  },
  {
    q: 'Apakah data saya aman?',
    a: 'Data tersimpan di database PostgreSQL milikmu sendiri. Koneksi ke API memakai HTTPS dan setiap permintaan wajib menyertakan token.',
  },
  {
    q: 'Apakah ReQup berbayar?',
    a: 'Tidak. ReQup dibuat untuk pemakaian pribadi dan berjalan di layanan gratis Vercel dan Neon. Tidak ada langganan atau iklan.',
  },
]

const features = [
  {
    no: '01',
    title: 'Screenshot struk, sisanya beres',
    body: 'Ketuk 2x belakang iPhone saat layar struk GoPay terbuka. OCR bawaan iOS membaca teksnya, parser kami mengambil nominal, merchant, tanggal, dan tipe transaksi.',
    points: ['Tanpa ngetik nominal', 'Deteksi pemasukan vs pengeluaran', 'Dedup mencegah transaksi dobel'],
  },
  {
    no: '02',
    title: 'Satu dashboard untuk semua sumber',
    body: 'GoPay, rekening bank, atau catatan manual masuk ke aliran yang sama. Saldo, pemasukan, pengeluaran bulanan, dan breakdown kategori langsung terhitung.',
    points: ['Filter per bulan', 'Ringkasan per kategori', 'Bisa dibuka seperti aplikasi di layar utama'],
  },
  {
    no: '03',
    title: 'Pemasukan transfer ikut tercatat',
    body: 'Terima transfer GoPay atau bank? Screenshot struknya atau tambah cepat lewat form. ReQup membedakan uang masuk dari top-up saldo sendiri.',
    points: ['Kategori Pemasukan otomatis', 'Sumber transaksi tersimpan', 'Koreksi kategori kapan saja'],
  },
]
</script>

<template>
  <div class="bg-ground text-ink antialiased">
    <!-- Announcement -->
    <div class="border-b border-hairline bg-surface px-6 py-2.5 text-center text-[13px] leading-snug text-ink-2">
      Baru: input struk GoPay lewat Back Tap iPhone, tanpa ngetik.
      <a href="#fitur" class="font-medium text-accent-text underline underline-offset-4">Lihat cara kerjanya</a>
    </div>

    <!-- Header -->
    <header class="sticky top-0 z-40 px-4 pt-4 sm:px-6">
      <div class="mx-auto flex max-w-[1200px] items-center justify-between gap-3 rounded-full border border-hairline bg-ground/90 px-3 py-2 backdrop-blur-md sm:px-4">
        <a href="/" class="flex items-center gap-2.5 rounded-full">
          <span class="flex h-8 w-8 items-center justify-center rounded-lg bg-accent text-base font-bold text-accent-ink">R</span>
          <span class="text-base font-semibold tracking-tight">ReQup</span>
        </a>
        <nav aria-label="Navigasi utama" class="hidden items-center gap-1 md:flex">
          <a href="#fitur" class="rounded-full px-3 py-1.5 text-sm text-ink-2 transition-colors hover:bg-surface hover:text-ink">Fitur</a>
          <a href="#testimoni" class="rounded-full px-3 py-1.5 text-sm text-ink-2 transition-colors hover:bg-surface hover:text-ink">Testimoni</a>
          <a href="#unduh" class="rounded-full px-3 py-1.5 text-sm text-ink-2 transition-colors hover:bg-surface hover:text-ink">Unduh</a>
          <a href="#faq" class="rounded-full px-3 py-1.5 text-sm text-ink-2 transition-colors hover:bg-surface hover:text-ink">FAQ</a>
        </nav>
        <div class="flex items-center gap-2">
          <ThemeToggle />
          <a href="/app" class="rounded-full bg-accent px-4 py-2 text-sm font-semibold text-accent-ink transition-opacity hover:opacity-90">
            Buka Aplikasi
          </a>
        </div>
      </div>
    </header>

    <main>
      <!-- Hero -->
      <section class="px-6 pb-16 pt-14 md:pb-24 md:pt-24">
        <div class="mx-auto max-w-[1200px]">
          <div class="mx-auto max-w-3xl text-center">
            <p class="mb-4 text-xs font-medium uppercase tracking-[0.18em] text-ink-3">Pencatatan keuangan pribadi</p>
            <h1 class="text-[36px] font-medium leading-[1.08] tracking-[-0.025em] md:text-[48px]">
              Semua transaksi GoPay-mu, rapi sendiri di satu tempat.
            </h1>
            <p class="mx-auto mt-5 max-w-xl text-base leading-relaxed text-ink-2">
              ReQup membaca struk GoPay dan transfer bank, lalu menyusunnya jadi saldo, ringkasan bulanan, dan riwayat yang bisa dibuka dari iPhone-mu.
            </p>
            <div class="mt-8 flex flex-col items-center justify-center gap-3 sm:flex-row">
              <a href="/app" class="w-full rounded-full bg-accent px-6 py-3 text-center text-sm font-semibold text-accent-ink transition-opacity hover:opacity-90 sm:w-auto">
                Buka Aplikasi
              </a>
              <a href="#fitur" class="w-full rounded-full border border-hairline bg-ground px-6 py-3 text-center text-sm font-medium text-ink transition-colors hover:bg-surface sm:w-auto">
                Lihat cara kerjanya
              </a>
            </div>
          </div>

          <!-- Product mockup -->
          <div class="mx-auto mt-12 max-w-5xl rounded-2xl border border-hairline bg-surface p-2 shadow-sm sm:mt-16 sm:p-3">
            <div class="overflow-hidden rounded-xl border border-hairline bg-ground">
              <div class="flex items-center gap-2 border-b border-hairline px-4 py-2.5">
                <span class="h-2.5 w-2.5 rounded-full bg-hairline" />
                <span class="h-2.5 w-2.5 rounded-full bg-hairline" />
                <span class="h-2.5 w-2.5 rounded-full bg-hairline" />
                <span class="mx-auto rounded-full border border-hairline bg-surface px-3 py-1 text-[11px] text-ink-3">re-qup.vercel.app/app</span>
                <span class="hidden text-[11px] text-ink-3 sm:inline">Contoh data</span>
              </div>

              <div class="grid gap-4 p-4 sm:p-6 md:grid-cols-[1.1fr_1fr] md:gap-6">
                <div>
                  <div class="flex items-center justify-between">
                    <div>
                      <p class="text-xs uppercase tracking-widest text-ink-3">ReQup</p>
                      <p class="text-lg font-semibold">Keuangan</p>
                    </div>
                    <span class="rounded-full border border-hairline bg-surface px-3 py-1 text-xs text-ink-2">Jan 2027</span>
                  </div>

                  <div class="mt-4 rounded-xl bg-accent p-4 text-accent-ink sm:p-5">
                    <p class="text-xs uppercase tracking-widest">Saldo</p>
                    <p class="mt-1 text-2xl font-medium tracking-tight sm:text-3xl">Rp 4.250.000</p>
                    <div class="mt-4 grid grid-cols-2 gap-3 border-t border-accent-ink/30 pt-3">
                      <div>
                        <p class="text-[11px]">Pemasukan bulan ini</p>
                        <p class="mt-0.5 text-sm font-semibold">+Rp 6.500.000</p>
                      </div>
                      <div>
                        <p class="text-[11px]">Pengeluaran bulan ini</p>
                        <p class="mt-0.5 text-sm font-semibold">-Rp 2.250.000</p>
                      </div>
                    </div>
                  </div>

                  <div class="mt-4 rounded-xl border border-hairline bg-surface p-4">
                    <p class="mb-3 text-xs font-semibold text-ink-2">Pengeluaran per kategori</p>
                    <div class="space-y-3">
                      <div v-for="c in categories" :key="c.name">
                        <div class="mb-1 flex justify-between gap-2 text-[11px]">
                          <span class="text-ink-2">{{ c.name }}</span>
                          <span class="shrink-0 text-ink-3">{{ c.total }}</span>
                        </div>
                        <div class="h-1.5 overflow-hidden rounded-full bg-hairline">
                          <div class="h-full rounded-full bg-ink-2" :style="{ width: c.pct + '%' }" />
                        </div>
                      </div>
                    </div>
                  </div>
                </div>

                <div class="rounded-xl border border-hairline bg-surface p-4">
                  <div class="mb-2 flex items-center justify-between">
                    <p class="text-xs font-semibold text-ink-2">Riwayat Jan 2027</p>
                    <span class="text-[11px] text-ink-3">4 transaksi</span>
                  </div>
                  <ul class="divide-y divide-hairline">
                    <li v-for="t in sampleTx" :key="t.merchant" class="flex items-center gap-3 py-3">
                      <span
                        class="flex h-8 w-8 shrink-0 items-center justify-center rounded-full text-sm font-bold"
                        :class="t.type === 'in' ? 'bg-pos/10 text-pos' : 'bg-neg/10 text-neg'"
                      >
                        {{ t.type === 'in' ? '+' : '−' }}
                      </span>
                      <span class="min-w-0 flex-1">
                        <span class="block truncate text-sm font-medium">{{ t.merchant }}</span>
                        <span class="block truncate text-[11px] text-ink-3">{{ t.meta }}</span>
                      </span>
                      <span class="shrink-0 text-sm font-semibold" :class="t.type === 'in' ? 'text-pos' : 'text-neg'">
                        {{ t.amount }}
                      </span>
                    </li>
                  </ul>
                  <div class="mt-3 rounded-lg border border-dashed border-hairline px-3 py-2 text-center text-[11px] text-ink-3">
                    + Tambah transaksi
                  </div>
                </div>
              </div>
            </div>
          </div>

          <p class="mx-auto mt-6 max-w-xl text-center text-sm text-ink-3">
            Jalan di iPhone 13 lewat Safari — tanpa App Store, tanpa ngetik nominal.
          </p>

          <dl class="mx-auto mt-10 grid max-w-3xl grid-cols-3 gap-4 border-t border-hairline pt-8 text-center">
            <div>
              <dt class="sr-only">Jalur input</dt>
              <dd class="text-2xl font-medium tracking-tight md:text-[32px]">3</dd>
              <dd class="mt-1 text-xs text-ink-3 md:text-sm">jalur input transaksi</dd>
            </div>
            <div>
              <dt class="sr-only">Waktu catat</dt>
              <dd class="text-2xl font-medium tracking-tight md:text-[32px]">±5 dtk</dd>
              <dd class="mt-1 text-xs text-ink-3 md:text-sm">per struk lewat Back Tap</dd>
            </div>
            <div>
              <dt class="sr-only">Biaya</dt>
              <dd class="text-2xl font-medium tracking-tight md:text-[32px]">Rp 0</dd>
              <dd class="mt-1 text-xs text-ink-3 md:text-sm">tanpa langganan</dd>
            </div>
          </dl>
        </div>
      </section>

      <!-- Features -->
      <section id="fitur" class="scroll-mt-24 px-6 py-16 md:py-24">
        <div class="mx-auto max-w-[1200px]">
          <div class="max-w-2xl">
            <p class="text-xs font-medium uppercase tracking-[0.18em] text-ink-3">Fitur</p>
            <h2 class="mt-3 text-[30px] font-medium leading-tight tracking-[-0.02em] md:text-[40px]">
              Tiga jalur masuk, satu catatan yang rapi.
            </h2>
            <p class="mt-4 text-base leading-relaxed text-ink-2">
              Tidak semua transaksi datang dari GoPay. ReQup menerima struk, screenshot transfer, dan input manual ke tabel yang sama.
            </p>
          </div>

          <div class="mt-14 space-y-16 md:mt-20 md:space-y-24">
            <!-- Feature 1 -->
            <div class="grid items-center gap-8 md:grid-cols-2 md:gap-16">
              <div>
                <p class="text-xs font-medium tracking-widest text-accent-text">{{ features[0].no }}</p>
                <h3 class="mt-2 text-2xl font-medium tracking-tight md:text-[28px]">{{ features[0].title }}</h3>
                <p class="mt-3 leading-relaxed text-ink-2">{{ features[0].body }}</p>
                <ul class="mt-5 space-y-2 text-sm text-ink-2">
                  <li v-for="p in features[0].points" :key="p" class="flex items-start gap-2">
                    <span class="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-accent" />{{ p }}
                  </li>
                </ul>
              </div>
              <div class="rounded-2xl border border-hairline bg-surface p-5 sm:p-6">
                <p class="text-[11px] font-medium uppercase tracking-widest text-ink-3">Teks hasil OCR</p>
                <div class="mt-3 rounded-xl border border-hairline bg-ground p-4 text-sm leading-relaxed text-ink-2">
                  <p>Pembayaran berhasil</p>
                  <p class="font-semibold text-ink">Rp 18.000</p>
                  <p>ke Kopi Kenangan</p>
                  <p class="text-ink-3">29 Des 2026 14.32</p>
                </div>
                <p class="my-3 text-center text-ink-3" aria-hidden="true">↓</p>
                <p class="text-[11px] font-medium uppercase tracking-widest text-ink-3">Tersimpan otomatis</p>
                <div class="mt-3 flex items-center gap-3 rounded-xl border border-hairline bg-ground p-4">
                  <span class="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-neg/10 text-sm font-bold text-neg">−</span>
                  <span class="min-w-0 flex-1">
                    <span class="block truncate text-sm font-medium">Kopi Kenangan</span>
                    <span class="block text-xs text-ink-3">Makanan &amp; Minuman · out · gopay</span>
                  </span>
                  <span class="shrink-0 text-sm font-semibold text-neg">-Rp 18.000</span>
                </div>
              </div>
            </div>

            <!-- Feature 2 -->
            <div class="grid items-center gap-8 md:grid-cols-2 md:gap-16">
              <div class="md:order-2">
                <p class="text-xs font-medium tracking-widest text-accent-text">{{ features[1].no }}</p>
                <h3 class="mt-2 text-2xl font-medium tracking-tight md:text-[28px]">{{ features[1].title }}</h3>
                <p class="mt-3 leading-relaxed text-ink-2">{{ features[1].body }}</p>
                <ul class="mt-5 space-y-2 text-sm text-ink-2">
                  <li v-for="p in features[1].points" :key="p" class="flex items-start gap-2">
                    <span class="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-accent" />{{ p }}
                  </li>
                </ul>
              </div>
              <div class="rounded-2xl border border-hairline bg-surface p-5 sm:p-6 md:order-1">
                <div class="grid grid-cols-2 gap-3">
                  <div class="rounded-xl border border-hairline bg-ground p-4">
                    <p class="text-xs text-ink-3">Pemasukan</p>
                    <p class="mt-1 text-lg font-semibold text-pos">+Rp 6.500.000</p>
                  </div>
                  <div class="rounded-xl border border-hairline bg-ground p-4">
                    <p class="text-xs text-ink-3">Pengeluaran</p>
                    <p class="mt-1 text-lg font-semibold text-neg">-Rp 2.250.000</p>
                  </div>
                </div>
                <div class="mt-3 rounded-xl border border-hairline bg-ground p-4">
                  <div class="mb-3 flex items-center justify-between">
                    <p class="text-xs font-semibold text-ink-2">Januari 2027</p>
                    <span class="rounded-full bg-surface px-2 py-0.5 text-[11px] text-ink-3">Sisa Rp 4.250.000</span>
                  </div>
                  <div class="space-y-3">
                    <div v-for="c in categories.slice(0, 3)" :key="c.name">
                      <div class="mb-1 flex justify-between gap-2 text-[11px]">
                        <span class="text-ink-2">{{ c.name }}</span>
                        <span class="text-ink-3">{{ c.pct }}%</span>
                      </div>
                      <div class="h-1.5 overflow-hidden rounded-full bg-hairline">
                        <div class="h-full rounded-full bg-ink-2" :style="{ width: c.pct + '%' }" />
                      </div>
                    </div>
                  </div>
                </div>
                <div class="mt-3 flex flex-wrap gap-2">
                  <span class="rounded-full border border-hairline bg-ground px-3 py-1 text-[11px] text-ink-2">gopay</span>
                  <span class="rounded-full border border-hairline bg-ground px-3 py-1 text-[11px] text-ink-2">bca</span>
                  <span class="rounded-full border border-hairline bg-ground px-3 py-1 text-[11px] text-ink-2">manual</span>
                </div>
              </div>
            </div>

            <!-- Feature 3 -->
            <div class="grid items-center gap-8 md:grid-cols-2 md:gap-16">
              <div>
                <p class="text-xs font-medium tracking-widest text-accent-text">{{ features[2].no }}</p>
                <h3 class="mt-2 text-2xl font-medium tracking-tight md:text-[28px]">{{ features[2].title }}</h3>
                <p class="mt-3 leading-relaxed text-ink-2">{{ features[2].body }}</p>
                <ul class="mt-5 space-y-2 text-sm text-ink-2">
                  <li v-for="p in features[2].points" :key="p" class="flex items-start gap-2">
                    <span class="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-accent" />{{ p }}
                  </li>
                </ul>
              </div>
              <div class="rounded-2xl border border-hairline bg-surface p-5 sm:p-6">
                <div class="flex items-center gap-3 rounded-xl border border-hairline bg-ground p-4">
                  <span class="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-pos/10 text-sm font-bold text-pos">+</span>
                  <span class="min-w-0 flex-1">
                    <span class="block truncate text-sm font-medium">Budi Santoso</span>
                    <span class="block text-xs text-ink-3">Transfer masuk · Pemasukan · 29 Des</span>
                  </span>
                  <span class="shrink-0 text-sm font-semibold text-pos">+Rp 250.000</span>
                </div>
                <div class="mt-3 rounded-xl border border-hairline bg-ground p-4">
                  <p class="text-[11px] font-medium uppercase tracking-widest text-ink-3">Tambah cepat</p>
                  <div class="mt-3 grid grid-cols-2 gap-2">
                    <span class="rounded-lg border border-pos/40 bg-pos/10 px-3 py-2 text-center text-xs font-semibold text-pos">Pemasukan</span>
                    <span class="rounded-lg border border-hairline px-3 py-2 text-center text-xs text-ink-3">Pengeluaran</span>
                  </div>
                  <div class="mt-2 rounded-lg border border-hairline px-3 py-2.5 text-sm text-ink-3">Nominal · Rp 250.000</div>
                  <div class="mt-2 rounded-lg border border-hairline px-3 py-2.5 text-sm text-ink-3">Merchant · Budi Santoso</div>
                  <div class="mt-3 rounded-full bg-accent px-4 py-2.5 text-center text-xs font-semibold text-accent-ink">Simpan</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- Testimonials -->
      <section id="testimoni" class="scroll-mt-24 px-6 py-16 md:py-24">
        <div class="mx-auto max-w-[1200px]">
          <div class="max-w-2xl">
            <p class="text-xs font-medium uppercase tracking-[0.18em] text-ink-3">Testimoni</p>
            <h2 class="mt-3 text-[30px] font-medium leading-tight tracking-[-0.02em] md:text-[40px]">
              Dibuat karena malas mencatat manual.
            </h2>
            <p class="mt-4 text-base leading-relaxed text-ink-2">
              Tiga contoh tanggapan yang menggambarkan pengalaman yang ingin kami berikan. Testimoni ini ilustrasi, bukan kutipan pengguna nyata.
            </p>
          </div>

          <div class="mt-10 divide-y divide-hairline border-t border-hairline">
            <figure class="grid gap-5 py-8 md:grid-cols-[1fr_240px] md:gap-10">
              <blockquote class="text-lg font-medium leading-snug tracking-[-0.01em] md:text-xl">
                “Dulu mager banget catat pengeluaran. Sekarang habis bayar tinggal ketuk dua kali, struknya sudah masuk dashboard.”
              </blockquote>
              <figcaption class="flex items-center gap-3 md:flex-col md:items-start md:gap-2">
                <span class="flex h-10 w-10 items-center justify-center rounded-full border border-hairline bg-surface text-sm font-semibold">AR</span>
                <span>
                  <span class="block text-sm font-medium">Alya Ramadhani</span>
                  <span class="block text-sm text-ink-3">Karyawan kantor · profil ilustrasi</span>
                </span>
              </figcaption>
            </figure>
            <figure class="grid gap-5 py-8 md:grid-cols-[1fr_240px] md:gap-10">
              <blockquote class="text-lg font-medium leading-snug tracking-[-0.01em] md:text-xl">
                “Pemasukan dari transfer bank akhirnya kelihatan utuh. Saldo dan pengeluaran bulanan nggak perlu dihitung ulang di spreadsheet.”
              </blockquote>
              <figcaption class="flex items-center gap-3 md:flex-col md:items-start md:gap-2">
                <span class="flex h-10 w-10 items-center justify-center rounded-full border border-hairline bg-surface text-sm font-semibold">BP</span>
                <span>
                  <span class="block text-sm font-medium">Bagas Prakoso</span>
                  <span class="block text-sm text-ink-3">Pekerja lepas · profil ilustrasi</span>
                </span>
              </figcaption>
            </figure>
            <figure class="grid gap-5 py-8 md:grid-cols-[1fr_240px] md:gap-10">
              <blockquote class="text-lg font-medium leading-snug tracking-[-0.01em] md:text-xl">
                “Yang penting buat saya: data ada di database sendiri, bukan aplikasi orang lain. Tampilannya juga enak dibuka di iPhone.”
              </blockquote>
              <figcaption class="flex items-center gap-3 md:flex-col md:items-start md:gap-2">
                <span class="flex h-10 w-10 items-center justify-center rounded-full border border-hairline bg-surface text-sm font-semibold">SN</span>
                <span>
                  <span class="block text-sm font-medium">Sinta Nugroho</span>
                  <span class="block text-sm text-ink-3">Mahasiswa · profil ilustrasi</span>
                </span>
              </figcaption>
            </figure>
          </div>
        </div>
      </section>

      <!-- Download -->
      <section id="unduh" class="scroll-mt-24 px-6 py-16 md:py-24">
        <div class="mx-auto max-w-[1200px]">
          <div class="max-w-2xl">
            <p class="text-xs font-medium uppercase tracking-[0.18em] text-ink-3">Unduh</p>
            <h2 class="mt-3 text-[30px] font-medium leading-tight tracking-[-0.02em] md:text-[40px]">
              Pasang di layar utama, tanpa App Store.
            </h2>
            <p class="mt-4 text-base leading-relaxed text-ink-2">
              ReQup adalah PWA. Buka web ini di browser HP-mu lalu tambahkan ke layar utama — ikonnya muncul seperti aplikasi biasa.
            </p>
          </div>

          <div class="mt-10 grid gap-4 md:grid-cols-3">
            <div class="rounded-lg border border-hairline bg-surface p-6">
              <p class="text-xs font-medium uppercase tracking-widest text-ink-3">iPhone &amp; iPad</p>
              <h3 class="mt-2 text-lg font-medium">Safari</h3>
              <p class="mt-2 text-sm leading-relaxed text-ink-2">Buka halaman ini di Safari, lalu tambahkan ke Home Screen. Ukuran dan mode gelapnya ikut pengaturan iPhone.</p>
              <code class="mt-4 block rounded-lg border border-hairline bg-ground px-3 py-2 text-xs text-ink-2">Bagikan → Tambah ke Layar Utama</code>
              <a href="/app" class="mt-4 inline-block text-sm font-medium text-accent-text underline underline-offset-4">Buka Aplikasi</a>
            </div>
            <div class="rounded-lg border border-hairline bg-surface p-6">
              <p class="text-xs font-medium uppercase tracking-widest text-ink-3">Android</p>
              <h3 class="mt-2 text-lg font-medium">Chrome</h3>
              <p class="mt-2 text-sm leading-relaxed text-ink-2">Buka di Chrome, lalu pilih instal aplikasi dari menu browser. Bisa juga lewat tombol install di address bar.</p>
              <code class="mt-4 block rounded-lg border border-hairline bg-ground px-3 py-2 text-xs text-ink-2">Menu ⋮ → Instal aplikasi</code>
              <a href="/app" class="mt-4 inline-block text-sm font-medium text-accent-text underline underline-offset-4">Buka Aplikasi</a>
            </div>
            <div class="rounded-lg border border-hairline bg-surface p-6">
              <p class="text-xs font-medium uppercase tracking-widest text-ink-3">Desktop</p>
              <h3 class="mt-2 text-lg font-medium">Browser modern</h3>
              <p class="mt-2 text-sm leading-relaxed text-ink-2">Tidak wajib dipasang. Buka langsung di browser, atau pakai opsi Install dari menu browser kalau ingin jendela sendiri.</p>
              <code class="mt-4 block rounded-lg border border-hairline bg-ground px-3 py-2 text-xs text-ink-2">/app → Install (opsional)</code>
              <a href="/app" class="mt-4 inline-block text-sm font-medium text-accent-text underline underline-offset-4">Buka Aplikasi</a>
            </div>
          </div>
        </div>
      </section>

      <!-- FAQ -->
      <section id="faq" class="scroll-mt-24 px-6 py-16 md:py-24">
        <div class="mx-auto max-w-[1200px]">
          <div class="max-w-2xl">
            <p class="text-xs font-medium uppercase tracking-[0.18em] text-ink-3">FAQ</p>
            <h2 class="mt-3 text-[30px] font-medium leading-tight tracking-[-0.02em] md:text-[40px]">
              Pertanyaan yang sering muncul.
            </h2>
          </div>

          <div class="mt-10 grid gap-x-12 gap-y-8 md:grid-cols-2">
            <div v-for="f in faqs" :key="f.q" class="border-t border-hairline pt-5">
              <h3 class="text-base font-semibold">{{ f.q }}</h3>
              <p class="mt-2 text-sm leading-relaxed text-ink-2">{{ f.a }}</p>
            </div>
          </div>
        </div>
      </section>
    </main>

    <!-- Footer -->
    <footer class="bg-inverse text-inverse-ink">
      <div class="mx-auto max-w-[1200px] px-6 pb-8 pt-14 md:pt-20">
        <div class="grid gap-10 md:grid-cols-[1.4fr_1fr_1fr_1fr]">
          <div>
            <div class="flex items-center gap-2.5">
              <span class="flex h-8 w-8 items-center justify-center rounded-lg bg-accent text-base font-bold text-accent-ink">R</span>
              <span class="text-base font-semibold tracking-tight">ReQup</span>
            </div>
            <p class="mt-4 max-w-xs text-sm leading-relaxed text-inverse-ink/80">
              Catatan pengeluaran dan pemasukan pribadi yang menerima struk GoPay, transfer bank, dan input manual.
            </p>
          </div>
          <div>
            <p class="text-xs font-medium uppercase tracking-widest text-inverse-ink/70">Aplikasi</p>
            <ul class="mt-3 space-y-2 text-sm">
              <li><a href="/app" class="text-inverse-ink/85 underline-offset-4 hover:underline">Buka Aplikasi</a></li>
              <li><a href="#fitur" class="text-inverse-ink/85 underline-offset-4 hover:underline">Fitur</a></li>
              <li><a href="#unduh" class="text-inverse-ink/85 underline-offset-4 hover:underline">Unduh</a></li>
            </ul>
          </div>
          <div>
            <p class="text-xs font-medium uppercase tracking-widest text-inverse-ink/70">Sumber</p>
            <ul class="mt-3 space-y-2 text-sm">
              <li><a href="#faq" class="text-inverse-ink/85 underline-offset-4 hover:underline">FAQ</a></li>
              <li><a href="https://re-qup.vercel.app/docs" class="text-inverse-ink/85 underline-offset-4 hover:underline">Dokumentasi API</a></li>
              <li><a href="https://github.com/rebu22/ReQup" class="text-inverse-ink/85 underline-offset-4 hover:underline">Kode di GitHub</a></li>
            </ul>
          </div>
          <div>
            <p class="text-xs font-medium uppercase tracking-widest text-inverse-ink/70">Lainnya</p>
            <ul class="mt-3 space-y-2 text-sm">
              <li><a href="#testimoni" class="text-inverse-ink/85 underline-offset-4 hover:underline">Testimoni</a></li>
              <li><a href="https://github.com/rebu22/ReQup/issues" class="text-inverse-ink/85 underline-offset-4 hover:underline">Laporkan masalah</a></li>
              <li><a href="mailto:pasyapahlev129@gmail.com" class="text-inverse-ink/85 underline-offset-4 hover:underline">Kontak</a></li>
            </ul>
          </div>
        </div>

        <div class="mt-14 overflow-hidden border-t border-inverse-ink/15 pt-8">
          <p class="select-none text-[clamp(4.5rem,22vw,17rem)] font-medium leading-[0.8] tracking-[-0.05em] text-inverse-ink">ReQup</p>
        </div>

        <div class="mt-8 flex flex-col gap-3 border-t border-inverse-ink/15 pt-5 text-xs text-inverse-ink/70 sm:flex-row sm:items-center sm:justify-between">
          <p>© 2027 ReQup. Dibuat untuk pemakaian pribadi.</p>
          <div class="flex items-center gap-4">
            <a href="https://github.com/rebu22/ReQup" class="inline-flex items-center gap-1.5 text-inverse-ink/80 underline-offset-4 hover:underline">
              <svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 .5C5.65.5.5 5.65.5 12c0 5.08 3.29 9.39 7.86 10.91.58.11.79-.25.79-.56v-2.17c-3.2.7-3.87-1.36-3.87-1.36-.52-1.33-1.28-1.68-1.28-1.68-1.04-.71.08-.7.08-.7 1.15.08 1.76 1.18 1.76 1.18 1.03 1.76 2.69 1.25 3.35.96.1-.75.4-1.25.73-1.54-2.55-.29-5.24-1.28-5.24-5.69 0-1.26.45-2.29 1.18-3.09-.12-.29-.51-1.46.11-3.05 0 0 .96-.31 3.15 1.18a10.9 10.9 0 0 1 5.74 0c2.18-1.49 3.14-1.18 3.14-1.18.63 1.59.24 2.76.12 3.05.74.8 1.18 1.83 1.18 3.09 0 4.42-2.7 5.39-5.26 5.68.41.36.78 1.06.78 2.14v3.17c0 .31.21.68.8.56A11.5 11.5 0 0 0 23.5 12C23.5 5.65 18.35.5 12 .5z"/></svg>
              GitHub
            </a>
            <span class="text-inverse-ink/50">Data di Neon Postgres · API di Vercel</span>
          </div>
        </div>
      </div>
    </footer>
  </div>
</template>
