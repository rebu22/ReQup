<script setup>
import { computed, onMounted, ref } from 'vue'
import ThemeToggle from './ThemeToggle.vue'

const TOKEN_KEY = 'requp_token'
const username = ref('')
const password = ref('')
const token = ref(localStorage.getItem(TOKEN_KEY) || '')
const loggingIn = ref(false)
const month = ref(new Date().toLocaleDateString('sv-SE').slice(0, 7))
const summary = ref(null)
const transactions = ref([])
const loading = ref(false)
const error = ref('')
const showForm = ref(false)
const showActions = ref(false)
const showScan = ref(false)
const scanning = ref(false)
const scanError = ref('')
const toast = ref('')
const fileInput = ref(null)
const saving = ref(false)

const emptyForm = () => ({
  type: 'out',
  amount: '',
  merchant: '',
  category: '',
  source: 'manual',
  when: new Date(Date.now() - new Date().getTimezoneOffset() * 60000).toISOString().slice(0, 16),
})
const form = ref(emptyForm())

const categories = [
  'Makanan & Minuman',
  'Transportasi',
  'Belanja',
  'Tagihan',
  'Pemasukan',
  'Lainnya',
]

const rupiah = new Intl.NumberFormat('id-ID', {
  style: 'currency',
  currency: 'IDR',
  maximumFractionDigits: 0,
})

const fmt = (n) => rupiah.format(Number(n || 0))
const fmtDate = (s) =>
  new Intl.DateTimeFormat('id-ID', {
    day: 'numeric',
    month: 'short',
    hour: '2-digit',
    minute: '2-digit',
  }).format(new Date(s))

const loggedIn = computed(() => !!token.value)
const maxCategory = computed(() =>
  Math.max(1, ...(summary.value?.by_category || []).map((c) => Number(c.total))),
)

async function api(path, options = {}) {
  const res = await fetch('/api' + path, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${token.value}`,
      ...(options.headers || {}),
    },
  })
  if (res.status === 401) {
    logout()
    throw new Error('Token salah atau sudah berubah')
  }
  const data = await res.json().catch(() => null)
  if (!res.ok) {
    const detail = data?.detail
    throw new Error(typeof detail === 'string' ? detail : detail?.[0]?.msg || `Gagal (${res.status})`)
  }
  return data
}

async function load() {
  if (!token.value) return
  loading.value = true
  error.value = ''
  try {
    const [s, t] = await Promise.all([
      api(`/summary?month=${month.value}`),
      api(`/transactions?month=${month.value}&limit=100`),
    ])
    summary.value = s
    transactions.value = t
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

async function login() {
  if (!username.value.trim() || !password.value) {
    error.value = 'Isi username dan kata sandi'
    return
  }
  loggingIn.value = true
  error.value = ''
  try {
    const res = await fetch('/api/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username: username.value.trim(), password: password.value }),
    })
    const data = await res.json().catch(() => null)
    if (!res.ok) {
      throw new Error(data?.detail || 'Username atau kata sandi salah')
    }
    token.value = data.token
    localStorage.setItem(TOKEN_KEY, data.token)
    password.value = ''
    await load()
  } catch (e) {
    error.value = e.message
  } finally {
    loggingIn.value = false
  }
}

function logout() {
  token.value = ''
  localStorage.removeItem(TOKEN_KEY)
  summary.value = null
  transactions.value = []
}

async function save() {
  if (!form.value.amount || Number(form.value.amount) <= 0) {
    error.value = 'Nominal harus lebih dari 0'
    return
  }
  saving.value = true
  error.value = ''
  try {
    const body = {
      amount: Number(form.value.amount),
      type: form.value.type,
      merchant: form.value.merchant.trim() || null,
      category: form.value.category || null,
      source: form.value.source || 'manual',
      transaction_date: new Date(form.value.when).toISOString(),
    }
    await api('/transactions', { method: 'POST', body: JSON.stringify(body) })
    showForm.value = false
    form.value = emptyForm()
    await load()
  } catch (e) {
    error.value = e.message
  } finally {
    saving.value = false
  }
}

function openForm() {
  showActions.value = false
  form.value = emptyForm()
  error.value = ''
  showForm.value = true
}

function openScan() {
  showActions.value = false
  scanError.value = ''
  showScan.value = true
}

function notify(message) {
  toast.value = message
  setTimeout(() => {
    if (toast.value === message) toast.value = ''
  }, 3500)
}

async function onFile(event) {
  const file = event.target.files?.[0]
  if (!file) return
  scanning.value = true
  scanError.value = ''
  try {
    if (!window.Tesseract) {
      await new Promise((resolve, reject) => {
        const s = document.createElement('script')
        s.src = 'https://cdn.jsdelivr.net/npm/tesseract.js@5/dist/tesseract.min.js'
        s.onload = resolve
        s.onerror = () => reject(new Error('Gagal memuat mesin OCR. Cek koneksi lalu coba lagi.'))
        document.head.appendChild(s)
      })
    }
    const worker = await window.Tesseract.createWorker('eng')
    let text = ''
    try {
      const result = await worker.recognize(file)
      text = result.data.text || ''
    } finally {
      await worker.terminate()
    }
    if (!text.trim()) throw new Error('Teks tidak terbaca dari gambar. Coba screenshot yang lebih jelas.')
    const res = await api('/transactions', {
      method: 'POST',
      body: JSON.stringify({ raw_text: text, source: 'gopay' }),
    })
    showScan.value = false
    await load()
    notify(
      res.duplicate
        ? 'Transaksi ini sudah pernah tercatat.'
        : `Tercatat: ${res.merchant || res.category} ${res.type === 'in' ? '+' : '-'}${fmt(res.amount)}`,
    )
  } catch (e) {
    scanError.value = e.message.includes('Nominal tidak terbaca')
      ? 'Nominal tidak terbaca dari screenshot. Coba screenshot ulang atau catat manual.'
      : e.message
  } finally {
    scanning.value = false
    if (fileInput.value) fileInput.value.value = ''
  }
}

onMounted(load)
</script>

<template>
  <div v-if="!loggedIn" class="relative flex min-h-dvh items-center justify-center p-6">
    <div class="absolute right-5 top-5"><ThemeToggle /></div>
    <div class="w-full max-w-sm">
      <div class="mb-8 text-center">
        <a
          href="/"
          class="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-accent text-2xl font-black text-accent-ink"
        >
          R
        </a>
        <h1 class="text-2xl font-semibold">Masuk ke ReQup</h1>
        <p class="mt-1 text-sm text-ink-3">Satu akun pribadi untuk mencatat keuanganmu.</p>
      </div>
      <p v-if="error" class="mb-3 rounded-xl border border-neg/40 bg-neg/10 px-4 py-3 text-sm text-neg">
        {{ error }}
      </p>
      <form class="space-y-3" @submit.prevent="login">
        <input
          v-model="username"
          type="text"
          placeholder="Username"
          aria-label="Username"
          autocomplete="username"
          autocapitalize="none"
          class="w-full rounded-xl border border-hairline bg-ground-alt px-4 py-3 text-sm text-ink outline-none focus:border-accent"
        />
        <input
          v-model="password"
          type="password"
          placeholder="Kata sandi"
          aria-label="Kata sandi"
          autocomplete="current-password"
          class="w-full rounded-xl border border-hairline bg-ground-alt px-4 py-3 text-sm text-ink outline-none focus:border-accent"
        />
        <button
          :disabled="loggingIn"
          class="w-full rounded-full bg-accent py-3 text-sm font-semibold text-accent-ink active:scale-[0.99] disabled:opacity-50"
        >
          {{ loggingIn ? 'Memeriksa…' : 'Masuk' }}
        </button>
      </form>
      <p class="mt-4 text-center text-xs leading-relaxed text-ink-3">
        Akun diatur di environment variable <code class="text-ink-2">APP_USERNAME</code> dan <code class="text-ink-2">APP_PASSWORD</code>.
      </p>
    </div>
  </div>

  <div v-else class="mx-auto max-w-xl px-4 pb-28 pt-6">
    <header class="mb-5 flex items-center justify-between gap-3">
      <div>
        <a href="/" class="text-xs uppercase tracking-widest text-ink-3">ReQup</a>
        <h1 class="text-2xl font-semibold">Keuangan</h1>
      </div>
      <div class="flex items-center gap-2">
        <input
          v-model="month"
          type="month"
          aria-label="Bulan"
          class="rounded-lg border border-hairline bg-ground-alt px-2 py-1.5 text-sm text-ink"
          @change="load"
        />
        <ThemeToggle />
        <button class="rounded-full border border-hairline px-2.5 py-1.5 text-xs text-ink-3" @click="logout">
          Keluar
        </button>
      </div>
    </header>

    <div
      v-if="toast"
      class="fixed left-1/2 top-4 z-50 w-max max-w-[90vw] -translate-x-1/2 rounded-full border border-hairline bg-ground px-4 py-2 text-center text-sm text-ink shadow-lg"
      role="status"
    >
      {{ toast }}
    </div>

    <p v-if="error" class="mb-4 rounded-xl border border-neg/40 bg-neg/10 px-4 py-3 text-sm text-neg">
      {{ error }}
    </p>

    <section class="mb-4 rounded-2xl border border-hairline bg-surface p-5">
      <p class="text-xs uppercase tracking-widest text-ink-3">Saldo</p>
      <p class="mt-1 text-3xl font-semibold tracking-tight">{{ fmt(summary?.balance) }}</p>
      <div class="mt-4 grid grid-cols-2 gap-3">
        <div class="rounded-xl border border-hairline bg-ground p-3">
          <p class="text-xs text-ink-3">Pemasukan bulan ini</p>
          <p class="mt-0.5 text-base font-semibold text-pos">+{{ fmt(summary?.total_in) }}</p>
        </div>
        <div class="rounded-xl border border-hairline bg-ground p-3">
          <p class="text-xs text-ink-3">Pengeluaran bulan ini</p>
          <p class="mt-0.5 text-base font-semibold text-neg">-{{ fmt(summary?.total_out) }}</p>
        </div>
      </div>
    </section>

    <section v-if="summary?.by_category?.length" class="mb-4 rounded-2xl border border-hairline bg-surface p-4">
      <h2 class="mb-3 text-sm font-semibold text-ink-2">Pengeluaran per kategori</h2>
      <div class="space-y-2.5">
        <div v-for="c in summary.by_category" :key="c.category">
          <div class="mb-1 flex justify-between text-xs">
            <span class="text-ink-2">{{ c.category }}</span>
            <span class="text-ink-3">{{ fmt(c.total) }}</span>
          </div>
          <div class="h-1.5 overflow-hidden rounded-full bg-hairline">
            <div class="h-full rounded-full bg-ink-2" :style="{ width: (Number(c.total) / maxCategory) * 100 + '%' }" />
          </div>
        </div>
      </div>
    </section>

    <section>
      <h2 class="mb-2 text-sm font-semibold text-ink-2">Riwayat {{ month }}</h2>
      <p v-if="loading" class="py-6 text-center text-sm text-ink-3">Memuat…</p>
      <p v-else-if="!transactions.length" class="rounded-2xl border border-dashed border-hairline py-8 text-center text-sm text-ink-3">
        Belum ada transaksi bulan ini.
      </p>
      <ul v-else class="divide-y divide-hairline overflow-hidden rounded-2xl border border-hairline bg-surface">
        <li v-for="t in transactions" :key="t.id" class="flex items-center gap-3 px-4 py-3">
          <div
            class="flex h-9 w-9 shrink-0 items-center justify-center rounded-full text-sm font-bold"
            :class="t.type === 'in' ? 'bg-pos/10 text-pos' : 'bg-neg/10 text-neg'"
          >
            {{ t.type === 'in' ? '+' : '−' }}
          </div>
          <div class="min-w-0 flex-1">
            <p class="truncate text-sm font-medium">{{ t.merchant || t.category || 'Transaksi' }}</p>
            <p class="truncate text-xs text-ink-3">
              {{ fmtDate(t.transaction_date) }} · {{ t.category }} · {{ t.source }}
            </p>
          </div>
          <p
            class="shrink-0 text-sm font-semibold"
            :class="t.type === 'in' ? 'text-pos' : 'text-neg'"
          >
            {{ t.type === 'in' ? '+' : '-' }}{{ fmt(t.amount) }}
          </p>
        </li>
      </ul>
    </section>

    <button
      class="fixed bottom-6 left-1/2 -translate-x-1/2 rounded-full bg-accent px-6 py-3.5 text-sm font-bold text-accent-ink shadow-lg active:scale-95"
      @click="showActions = true"
    >
      + Catat transaksi
    </button>

    <!-- Pilih cara input -->
    <div
      v-if="showActions"
      class="fixed inset-0 z-20 flex items-end justify-center bg-black/60 p-4 backdrop-blur-sm sm:items-center"
      @click.self="showActions = false"
    >
      <div class="w-full max-w-md rounded-2xl border border-hairline bg-ground p-5">
        <div class="mb-1 flex items-center justify-between">
          <h2 class="text-lg font-semibold">Catat transaksi</h2>
          <button type="button" class="text-ink-3" aria-label="Tutup" @click="showActions = false">✕</button>
        </div>
        <p class="mb-4 text-xs text-ink-3">Dua cara masukin transaksi hari ini.</p>
        <div class="space-y-2">
          <button
            type="button"
            class="flex w-full items-center gap-3 rounded-xl border border-hairline bg-surface p-4 text-left"
            @click="openScan"
          >
            <span class="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-accent text-accent-ink">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <path d="M4 7h3l2-2h6l2 2h3v12H4z" />
                <circle cx="12" cy="13" r="3.5" />
              </svg>
            </span>
            <span>
              <span class="block text-sm font-semibold">Scan Struk</span>
              <span class="block text-xs text-ink-3">Pilih screenshot struk GoPay dari galeri — dibaca otomatis.</span>
            </span>
          </button>
          <button
            type="button"
            class="flex w-full items-center gap-3 rounded-xl border border-hairline bg-surface p-4 text-left"
            @click="openForm"
          >
            <span class="flex h-10 w-10 shrink-0 items-center justify-center rounded-full border border-hairline text-sm font-bold text-ink-2">
              Rp
            </span>
            <span>
              <span class="block text-sm font-semibold">Catat Manual</span>
              <span class="block text-xs text-ink-3">Untuk tunai, transfer, atau pemasukan tanpa struk.</span>
            </span>
          </button>
        </div>
      </div>
    </div>

    <!-- Scan struk -->
    <div
      v-if="showScan"
      class="fixed inset-0 z-20 flex items-end justify-center bg-black/60 p-4 backdrop-blur-sm sm:items-center"
      @click.self="!scanning && (showScan = false)"
    >
      <div class="w-full max-w-md rounded-2xl border border-hairline bg-ground p-5">
        <div class="mb-4 flex items-center justify-between">
          <h2 class="text-lg font-semibold">Scan Struk</h2>
          <button
            type="button"
            class="text-ink-3 disabled:opacity-40"
            aria-label="Tutup"
            :disabled="scanning"
            @click="showScan = false"
          >
            ✕
          </button>
        </div>

        <p v-if="scanError" class="mb-3 rounded-xl border border-neg/40 bg-neg/10 px-4 py-3 text-sm text-neg">
          {{ scanError }}
        </p>

        <div v-if="scanning" class="py-8 text-center">
          <p class="text-sm font-medium">Membaca struk…</p>
          <p class="mt-1 text-xs text-ink-3">Pertama kali agak lama karena mengunduh mesin OCR.</p>
        </div>

        <template v-else>
          <p class="text-sm leading-relaxed text-ink-2">
            Pilih screenshot struk GoPay dari galeri. ReQup membaca nominal, merchant, tanggal, dan tipe transaksi.
          </p>
          <input ref="fileInput" type="file" accept="image/*" class="hidden" @change="onFile" />
          <button
            type="button"
            class="mt-4 w-full rounded-full bg-accent py-3 text-sm font-semibold text-accent-ink"
            @click="fileInput?.click()"
          >
            Pilih screenshot
          </button>
          <p class="mt-3 text-xs leading-relaxed text-ink-3">
            Sedang di layar struk? Ketuk 2x belakang iPhone untuk Back Tap Shortcut, atau screenshot dulu lalu pilih dari sini.
          </p>
        </template>
      </div>
    </div>

    <div
      v-if="showForm"
      class="fixed inset-0 z-20 flex items-end justify-center bg-black/60 p-4 backdrop-blur-sm sm:items-center"
      @click.self="showForm = false"
    >
      <form
        class="w-full max-w-md rounded-2xl border border-hairline bg-ground p-5"
        @submit.prevent="save"
      >
        <div class="mb-4 flex items-center justify-between">
          <h2 class="text-lg font-semibold">Tambah transaksi</h2>
          <button type="button" class="text-ink-3" aria-label="Tutup" @click="showForm = false">✕</button>
        </div>

        <div class="mb-3 grid grid-cols-2 gap-2">
          <button
            type="button"
            class="rounded-xl border py-2 text-sm font-semibold"
            :class="form.type === 'out' ? 'border-neg bg-neg/10 text-neg' : 'border-hairline text-ink-3'"
            @click="form.type = 'out'"
          >
            Pengeluaran
          </button>
          <button
            type="button"
            class="rounded-xl border py-2 text-sm font-semibold"
            :class="form.type === 'in' ? 'border-pos bg-pos/10 text-pos' : 'border-hairline text-ink-3'"
            @click="form.type = 'in'"
          >
            Pemasukan
          </button>
        </div>

        <label class="mb-3 block text-xs text-ink-3">
          Nominal (Rp)
          <input
            v-model="form.amount"
            type="number"
            min="1"
            inputmode="numeric"
            required
            class="mt-1 w-full rounded-xl border border-hairline bg-ground-alt px-3 py-2.5 text-base text-ink outline-none focus:border-accent"
          />
        </label>

        <label class="mb-3 block text-xs text-ink-3">
          Merchant / keterangan
          <input
            v-model="form.merchant"
            type="text"
            placeholder="mis. Kopi Kenangan"
            class="mt-1 w-full rounded-xl border border-hairline bg-ground-alt px-3 py-2.5 text-base text-ink outline-none focus:border-accent"
          />
        </label>

        <div class="mb-3 grid grid-cols-2 gap-3">
          <label class="block text-xs text-ink-3">
            Kategori
            <select
              v-model="form.category"
              class="mt-1 w-full rounded-xl border border-hairline bg-ground-alt px-3 py-2.5 text-sm text-ink outline-none focus:border-accent"
            >
              <option value="">Otomatis</option>
              <option v-for="c in categories" :key="c" :value="c">{{ c }}</option>
            </select>
          </label>
          <label class="block text-xs text-ink-3">
            Waktu
            <input
              v-model="form.when"
              type="datetime-local"
              required
              class="mt-1 w-full rounded-xl border border-hairline bg-ground-alt px-2 py-2.5 text-xs text-ink outline-none focus:border-accent"
            />
          </label>
        </div>

        <button
          :disabled="saving"
          class="mt-2 w-full rounded-full bg-accent py-3 text-sm font-bold text-accent-ink disabled:opacity-50"
        >
          {{ saving ? 'Menyimpan…' : 'Simpan' }}
        </button>
      </form>
    </div>
  </div>
</template>
