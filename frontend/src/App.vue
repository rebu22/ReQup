<script setup>
import { computed, onMounted, ref } from 'vue'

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
  <div v-if="!loggedIn" class="flex min-h-dvh items-center justify-center p-6">
    <div class="w-full max-w-sm">
      <div class="mb-8 text-center">
        <div class="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-emerald-500 text-2xl font-black text-slate-950">
          R
        </div>
        <h1 class="text-2xl font-bold">ReQup</h1>
        <p class="mt-1 text-sm text-slate-400">Masukkan API token sekali, tersimpan di perangkat ini.</p>
      </div>
      <form class="space-y-3" @submit.prevent="login">
        <input
          v-model="tokenInput"
          type="password"
          placeholder="API token"
          autocomplete="off"
          class="w-full rounded-xl border border-slate-700 bg-slate-900 px-4 py-3 text-sm outline-none focus:border-emerald-500"
        />
        <button class="w-full rounded-xl bg-emerald-500 py-3 text-sm font-semibold text-slate-950 active:scale-[0.99]">
          Masuk
        </button>
      </form>
    </div>
  </div>

  <div v-else class="mx-auto max-w-xl px-4 pb-28 pt-6">
    <header class="mb-5 flex items-center justify-between gap-3">
      <div>
        <p class="text-xs uppercase tracking-widest text-slate-500">ReQup</p>
        <h1 class="text-2xl font-bold">Keuangan</h1>
      </div>
      <div class="flex items-center gap-2">
        <input
          v-model="month"
          type="month"
          class="rounded-lg border border-slate-700 bg-slate-900 px-2 py-1.5 text-sm"
          @change="load"
        />
        <button class="rounded-lg border border-slate-700 px-2.5 py-1.5 text-xs text-slate-400" @click="logout">
          Keluar
        </button>
      </div>
    </header>

    <p v-if="error" class="mb-4 rounded-xl border border-red-900 bg-red-950/50 px-4 py-3 text-sm text-red-300">
      {{ error }}
    </p>

    <section class="mb-4 rounded-2xl border border-slate-800 bg-gradient-to-br from-slate-900 to-slate-950 p-5">
      <p class="text-xs uppercase tracking-widest text-slate-500">Saldo</p>
      <p class="mt-1 text-3xl font-bold tracking-tight">{{ fmt(summary?.balance) }}</p>
      <div class="mt-4 grid grid-cols-2 gap-3">
        <div class="rounded-xl bg-slate-900/80 p-3">
          <p class="text-xs text-slate-400">Pemasukan bulan ini</p>
          <p class="mt-0.5 text-base font-semibold text-emerald-400">+{{ fmt(summary?.total_in) }}</p>
        </div>
        <div class="rounded-xl bg-slate-900/80 p-3">
          <p class="text-xs text-slate-400">Pengeluaran bulan ini</p>
          <p class="mt-0.5 text-base font-semibold text-rose-400">-{{ fmt(summary?.total_out) }}</p>
        </div>
      </div>
    </section>

    <section v-if="summary?.by_category?.length" class="mb-4 rounded-2xl border border-slate-800 bg-slate-900/50 p-4">
      <h2 class="mb-3 text-sm font-semibold text-slate-300">Pengeluaran per kategori</h2>
      <div class="space-y-2.5">
        <div v-for="c in summary.by_category" :key="c.category">
          <div class="mb-1 flex justify-between text-xs">
            <span class="text-slate-300">{{ c.category }}</span>
            <span class="text-slate-400">{{ fmt(c.total) }}</span>
          </div>
          <div class="h-1.5 overflow-hidden rounded-full bg-slate-800">
            <div class="h-full rounded-full bg-emerald-500" :style="{ width: (Number(c.total) / maxCategory) * 100 + '%' }" />
          </div>
        </div>
      </div>
    </section>

    <section>
      <h2 class="mb-2 text-sm font-semibold text-slate-300">Riwayat {{ month }}</h2>
      <p v-if="loading" class="py-6 text-center text-sm text-slate-500">Memuat…</p>
      <p v-else-if="!transactions.length" class="rounded-2xl border border-dashed border-slate-800 py-8 text-center text-sm text-slate-500">
        Belum ada transaksi bulan ini.
      </p>
      <ul v-else class="divide-y divide-slate-800/70 overflow-hidden rounded-2xl border border-slate-800 bg-slate-900/50">
        <li v-for="t in transactions" :key="t.id" class="flex items-center gap-3 px-4 py-3">
          <div
            class="flex h-9 w-9 shrink-0 items-center justify-center rounded-full text-sm font-bold"
            :class="t.type === 'in' ? 'bg-emerald-500/15 text-emerald-400' : 'bg-rose-500/15 text-rose-400'"
          >
            {{ t.type === 'in' ? '+' : '−' }}
          </div>
          <div class="min-w-0 flex-1">
            <p class="truncate text-sm font-medium">{{ t.merchant || t.category || 'Transaksi' }}</p>
            <p class="truncate text-xs text-slate-500">
              {{ fmtDate(t.transaction_date) }} · {{ t.category }} · {{ t.source }}
            </p>
          </div>
          <p
            class="shrink-0 text-sm font-semibold"
            :class="t.type === 'in' ? 'text-emerald-400' : 'text-rose-300'"
          >
            {{ t.type === 'in' ? '+' : '-' }}{{ fmt(t.amount) }}
          </p>
        </li>
      </ul>
    </section>

    <button
      class="fixed bottom-6 right-1/2 translate-x-1/2 rounded-full bg-emerald-500 px-6 py-3.5 text-sm font-bold text-slate-950 shadow-lg shadow-emerald-500/20 active:scale-95"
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
        class="w-full max-w-md rounded-2xl border border-slate-800 bg-slate-900 p-5"
        @submit.prevent="save"
      >
        <div class="mb-4 flex items-center justify-between">
          <h2 class="text-lg font-bold">Tambah transaksi</h2>
          <button type="button" class="text-slate-400" @click="showForm = false">✕</button>
        </div>

        <div class="mb-3 grid grid-cols-2 gap-2">
          <button
            type="button"
            class="rounded-xl border py-2 text-sm font-semibold"
            :class="form.type === 'out' ? 'border-rose-500 bg-rose-500/10 text-rose-300' : 'border-slate-700 text-slate-400'"
            @click="form.type = 'out'"
          >
            Pengeluaran
          </button>
          <button
            type="button"
            class="rounded-xl border py-2 text-sm font-semibold"
            :class="form.type === 'in' ? 'border-emerald-500 bg-emerald-500/10 text-emerald-300' : 'border-slate-700 text-slate-400'"
            @click="form.type = 'in'"
          >
            Pemasukan
          </button>
        </div>

        <label class="mb-3 block text-xs text-slate-400">
          Nominal (Rp)
          <input
            v-model="form.amount"
            type="number"
            min="1"
            inputmode="numeric"
            required
            class="mt-1 w-full rounded-xl border border-slate-700 bg-slate-950 px-3 py-2.5 text-base text-slate-100 outline-none focus:border-emerald-500"
          />
        </label>

        <label class="mb-3 block text-xs text-slate-400">
          Merchant / keterangan
          <input
            v-model="form.merchant"
            type="text"
            placeholder="mis. Kopi Kenangan"
            class="mt-1 w-full rounded-xl border border-slate-700 bg-slate-950 px-3 py-2.5 text-base text-slate-100 outline-none focus:border-emerald-500"
          />
        </label>

        <div class="mb-3 grid grid-cols-2 gap-3">
          <label class="block text-xs text-slate-400">
            Kategori
            <select
              v-model="form.category"
              class="mt-1 w-full rounded-xl border border-slate-700 bg-slate-950 px-3 py-2.5 text-sm text-slate-100 outline-none focus:border-emerald-500"
            >
              <option value="">Otomatis</option>
              <option v-for="c in categories" :key="c" :value="c">{{ c }}</option>
            </select>
          </label>
          <label class="block text-xs text-slate-400">
            Waktu
            <input
              v-model="form.when"
              type="datetime-local"
              required
              class="mt-1 w-full rounded-xl border border-slate-700 bg-slate-950 px-2 py-2.5 text-xs text-slate-100 outline-none focus:border-emerald-500"
            />
          </label>
        </div>

        <button
          :disabled="saving"
          class="mt-2 w-full rounded-xl bg-emerald-500 py-3 text-sm font-bold text-slate-950 disabled:opacity-50"
        >
          {{ saving ? 'Menyimpan…' : 'Simpan' }}
        </button>
      </form>
    </div>
  </div>
</template>
