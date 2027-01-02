<script setup>
import { computed, onMounted, ref } from 'vue'
import ThemeToggle from './ThemeToggle.vue'

const TOKEN_KEY = 'requp_token'
const tokenInput = ref('')
const token = ref(localStorage.getItem(TOKEN_KEY) || '')
const month = ref(new Date().toLocaleDateString('sv-SE').slice(0, 7))
const summary = ref(null)
const transactions = ref([])
const loading = ref(false)
const error = ref('')
const showForm = ref(false)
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

function login() {
  const value = tokenInput.value.trim().replace(/^Bearer\s+/i, '')
  if (!value) return
  token.value = value
  localStorage.setItem(TOKEN_KEY, value)
  tokenInput.value = ''
  load()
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
  form.value = emptyForm()
  error.value = ''
  showForm.value = true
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
        <h1 class="text-2xl font-semibold">ReQup</h1>
        <p class="mt-1 text-sm text-ink-3">Masukkan API token sekali, tersimpan di perangkat ini.</p>
      </div>
      <form class="space-y-3" @submit.prevent="login">
        <input
          v-model="tokenInput"
          type="password"
          placeholder="API token"
          aria-label="API token"
          autocomplete="off"
          class="w-full rounded-xl border border-hairline bg-ground-alt px-4 py-3 text-sm text-ink outline-none focus:border-accent"
        />
        <button class="w-full rounded-full bg-accent py-3 text-sm font-semibold text-accent-ink active:scale-[0.99]">
          Masuk
        </button>
      </form>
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
      @click="openForm"
    >
      + Tambah transaksi
    </button>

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
