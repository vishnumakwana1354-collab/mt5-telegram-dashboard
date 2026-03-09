<template>
  <div class="dashboard">
    <!-- STAT CARDS -->
    <div class="stats-row">
      <div class="stat-card">
        <div class="stat-icon">💰</div>
        <div class="stat-content">
          <span class="stat-label">Balance</span>
          <span class="stat-value">{{ formatMoney(balance) }}</span>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">📈</div>
        <div class="stat-content">
          <span class="stat-label">Equity</span>
          <span class="stat-value">{{ formatMoney(equity) }}</span>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">🆓</div>
        <div class="stat-content">
          <span class="stat-label">Free Margin</span>
          <span class="stat-value">{{ formatMoney(freeMargin) }}</span>
        </div>
      </div>
      <div class="stat-card" :class="totalNetProfit >= 0 ? 'profit' : 'loss'">
        <div class="stat-icon">{{ totalNetProfit >= 0 ? '🟢' : '🔴' }}</div>
        <div class="stat-content">
          <span class="stat-label">Floating P/L (net)</span>
          <span :class="['stat-value', totalNetProfit >= 0 ? 'text-profit' : 'text-loss']">
            {{ totalNetProfit >= 0 ? '+' : '' }}{{ formatMoney(totalNetProfit) }}
          </span>
        </div>
      </div>
    </div>

    <!-- P/L SUMMARY SECTION -->
    <div class="pl-summary">
      <div class="pl-header">
        <div class="pl-title">
          <span class="pl-title-icon">📊</span>
          <span>Realized P/L</span>
        </div>
        <div class="pl-filters">
          <button 
            v-for="f in plFilters" 
            :key="f.key" 
            :class="['pl-filter-btn', { active: activePLFilter === f.key }]"
            @click="setPLFilter(f.key)"
          >
            {{ f.label }}
          </button>
          <!-- Custom date range -->
          <div class="custom-range" v-if="activePLFilter === 'custom'">
            <input type="date" v-model="customDateFrom" @change="loadPLSummary" class="date-input" />
            <span class="date-sep">→</span>
            <input type="date" v-model="customDateTo" @change="loadPLSummary" class="date-input" />
          </div>
        </div>
      </div>
      <div class="pl-stats">
        <div class="pl-stat-card">
          <span class="pl-stat-label">Trades</span>
          <span class="pl-stat-value">{{ plSummary.trades }}</span>
        </div>
        <div class="pl-stat-card">
          <span class="pl-stat-label">Gross Profit</span>
          <span class="pl-stat-value text-profit">+{{ formatMoney(plSummary.grossProfit) }}</span>
        </div>
        <div class="pl-stat-card">
          <span class="pl-stat-label">Gross Loss</span>
          <span class="pl-stat-value text-loss">{{ formatMoney(plSummary.grossLoss) }}</span>
        </div>
        <div class="pl-stat-card">
          <span class="pl-stat-label">Commission</span>
          <span class="pl-stat-value muted">{{ formatMoney(plSummary.commission) }}</span>
        </div>
        <div class="pl-stat-card">
          <span class="pl-stat-label">Swap</span>
          <span class="pl-stat-value muted">{{ formatMoney(plSummary.swap) }}</span>
        </div>
        <div class="pl-stat-card highlight" :class="plSummary.netProfit >= 0 ? 'profit' : 'loss'">
          <span class="pl-stat-label">Net P/L</span>
          <span :class="['pl-stat-value', 'big', plSummary.netProfit >= 0 ? 'text-profit' : 'text-loss']">
            {{ plSummary.netProfit >= 0 ? '+' : '' }}{{ formatMoney(plSummary.netProfit) }}
          </span>
        </div>
      </div>
    </div>

    <!-- TABS + TABLE -->
    <div class="table-container">
      <div class="table-header">
        <div class="tabs">
          <button 
            :class="['tab', { active: activeTab === 'open' }]"
            @click="activeTab = 'open'"
          >
            <span class="tab-dot open-dot"></span>
            Open Positions
            <span class="tab-badge" v-if="openPositions.length">{{ openPositions.length }}</span>
          </button>
          <button 
            :class="['tab', { active: activeTab === 'history' }]"
            @click="activeTab = 'history'; loadHistory()"
          >
            <span class="tab-dot history-dot"></span>
            Trade History
            <span class="tab-badge" v-if="historyTrades.length">{{ historyTrades.length }}</span>
          </button>
        </div>
        <div class="table-actions">
          <button class="refresh-btn" @click="refreshData" :class="{ spinning: isLoading }">
            🔄
          </button>
        </div>
      </div>

      <!-- Open Positions Table -->
      <div class="table-scroll" v-if="activeTab === 'open'">
        <table class="data-table" v-if="openPositions.length > 0">
          <thead>
            <tr>
              <th>Ticket</th>
              <th>Symbol</th>
              <th>Type</th>
              <th>Volume</th>
              <th>Open Price</th>
              <th>Current</th>
              <th>SL</th>
              <th>TP</th>
              <th>Swap</th>
              <th>Comm.</th>
              <th>Net Profit</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="pos in openPositions" :key="pos.ticket" class="trade-row">
              <td class="mono">{{ pos.ticket }}</td>
              <td class="symbol-cell">
                <span class="symbol-badge">{{ pos.symbol }}</span>
              </td>
              <td>
                <span :class="['type-badge', pos.type === 'BUY' ? 'buy' : 'sell']">
                  {{ pos.type }}
                </span>
              </td>
              <td class="mono">{{ pos.volume }}</td>
              <td class="mono">{{ formatPrice(pos.price_open) }}</td>
              <td class="mono">{{ formatPrice(pos.price_current) }}</td>
              <td class="mono muted">{{ pos.sl ? formatPrice(pos.sl) : '—' }}</td>
              <td class="mono muted">{{ pos.tp ? formatPrice(pos.tp) : '—' }}</td>
              <td class="mono muted">{{ pos.swap?.toFixed(2) || '0.00' }}</td>
              <td class="mono muted">{{ pos.commission?.toFixed(2) || '0.00' }}</td>
              <td :class="['mono', 'profit-cell', (pos.net_profit ?? pos.profit) >= 0 ? 'text-profit' : 'text-loss']">
                {{ (pos.net_profit ?? pos.profit) >= 0 ? '+' : '' }}{{ (pos.net_profit ?? pos.profit)?.toFixed(2) }}
              </td>
            </tr>
            <!-- Totals row -->
            <tr class="totals-row">
              <td colspan="8" class="mono totals-label">Total</td>
              <td class="mono muted">{{ totalSwap.toFixed(2) }}</td>
              <td class="mono muted">{{ totalCommission.toFixed(2) }}</td>
              <td :class="['mono', 'profit-cell', 'totals-value', totalNetProfit >= 0 ? 'text-profit' : 'text-loss']">
                {{ totalNetProfit >= 0 ? '+' : '' }}{{ totalNetProfit.toFixed(2) }}
              </td>
            </tr>
          </tbody>
        </table>
        <div class="empty-state" v-else>
          <span class="empty-icon">💤</span>
          <span class="empty-text">No open positions</span>
          <span class="empty-sub">Your active trades will appear here</span>
        </div>
      </div>

      <!-- History Table -->
      <div class="table-scroll" v-if="activeTab === 'history'">
        <table class="data-table" v-if="historyTrades.length > 0">
          <thead>
            <tr>
              <th>Ticket</th>
              <th>Symbol</th>
              <th>Type</th>
              <th>Volume</th>
              <th>Price</th>
              <th>Commission</th>
              <th>Swap</th>
              <th>Net Profit</th>
              <th>Time</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="deal in historyTrades" :key="deal.ticket" class="trade-row">
              <td class="mono">{{ deal.ticket }}</td>
              <td class="symbol-cell">
                <span class="symbol-badge">{{ deal.symbol }}</span>
              </td>
              <td>
                <span :class="['type-badge', deal.type === 'BUY' ? 'buy' : 'sell']">
                  {{ deal.type }}
                </span>
              </td>
              <td class="mono">{{ deal.volume }}</td>
              <td class="mono">{{ formatPrice(deal.price) }}</td>
              <td class="mono muted">{{ deal.commission?.toFixed(2) }}</td>
              <td class="mono muted">{{ deal.swap?.toFixed(2) }}</td>
              <td :class="['mono', 'profit-cell', (deal.net_profit ?? deal.profit) >= 0 ? 'text-profit' : 'text-loss']">
                {{ (deal.net_profit ?? deal.profit) >= 0 ? '+' : '' }}{{ (deal.net_profit ?? deal.profit)?.toFixed(2) }}
              </td>
              <td class="mono muted">{{ formatTime(deal.time) }}</td>
            </tr>
          </tbody>
        </table>
        <div class="empty-state" v-else>
          <span class="empty-icon">📋</span>
          <span class="empty-text">No trade history</span>
          <span class="empty-sub">Closed trades from the last 30 days will appear here</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'

// Mock data for when API is not available
function getMockPositions() {
  return [
    { ticket: 10001, symbol: 'EURUSD', type: 'BUY', volume: 0.10, price_open: 1.08850, price_current: 1.09020, sl: 1.08500, tp: 1.09500, profit: 17.00, swap: -0.32, commission: -0.70, net_profit: 15.98, time: Math.floor(Date.now() / 1000) - 7200 },
    { ticket: 10002, symbol: 'EURUSD', type: 'SELL', volume: 0.05, price_open: 1.09100, price_current: 1.09020, sl: 1.09400, tp: 1.08700, profit: 4.00, swap: -0.15, commission: -0.35, net_profit: 3.50, time: Math.floor(Date.now() / 1000) - 3600 },
    { ticket: 10003, symbol: 'GBPUSD', type: 'BUY', volume: 0.20, price_open: 1.26340, price_current: 1.26500, sl: 0, tp: 0, profit: 32.00, swap: -1.20, commission: -1.40, net_profit: 29.40, time: Math.floor(Date.now() / 1000) - 14400 },
    { ticket: 10004, symbol: 'XAUUSD', type: 'SELL', volume: 0.01, price_open: 2045.50, price_current: 2042.30, sl: 2060.00, tp: 2020.00, profit: 3.20, swap: 0.00, commission: -0.50, net_profit: 2.70, time: Math.floor(Date.now() / 1000) - 1800 },
    { ticket: 10005, symbol: 'USDJPY', type: 'BUY', volume: 0.15, price_open: 150.250, price_current: 150.100, sl: 149.800, tp: 151.000, profit: -22.50, swap: -0.80, commission: -0.75, net_profit: -24.05, time: Math.floor(Date.now() / 1000) - 900 },
  ]
}

function getMockHistory() {
  const now = Math.floor(Date.now() / 1000)
  return [
    { ticket: 9001, order: 9001, symbol: 'EURUSD', type: 'BUY', volume: 0.10, price: 1.08500, profit: 35.20, commission: -0.70, swap: -0.12, net_profit: 34.38, time: now - 3600 },
    { ticket: 9002, order: 9002, symbol: 'GBPUSD', type: 'SELL', volume: 0.05, price: 1.26800, profit: -12.40, commission: -0.35, swap: 0.05, net_profit: -12.70, time: now - 7200 },
    { ticket: 9003, order: 9003, symbol: 'XAUUSD', type: 'BUY', volume: 0.02, price: 2030.00, profit: 28.60, commission: -1.40, swap: -0.80, net_profit: 26.40, time: now - 86400 },
    { ticket: 9004, order: 9004, symbol: 'EURUSD', type: 'SELL', volume: 0.20, price: 1.09200, profit: 44.00, commission: -1.40, swap: -0.24, net_profit: 42.36, time: now - 172800 },
    { ticket: 9005, order: 9005, symbol: 'USDJPY', type: 'BUY', volume: 0.10, price: 149.800, profit: -8.30, commission: -0.50, swap: 0.15, net_profit: -8.65, time: now - 345600 },
    { ticket: 9006, order: 9006, symbol: 'AUDUSD', type: 'SELL', volume: 0.15, price: 0.65400, profit: 18.90, commission: -0.75, swap: -0.30, net_profit: 17.85, time: now - 518400 },
  ]
}

function getMockAccount() {
  return {
    name: 'Demo Account',
    server: 'VantageDemo-MT5',
    balance: 10842.35,
    equity: 10876.05,
    margin_free: 10654.20,
    currency: 'USD'
  }
}

export default {
  name: 'Dashboard',
  emits: ['account-loaded'],
  props: {
    isConnected: Boolean
  },
  data() {
    return {
      balance: 0,
      equity: 0,
      freeMargin: 0,
      currency: 'USD',
      openPositions: [],
      historyTrades: [],
      activeTab: 'open',
      isLoading: false,
      refreshInterval: null,
      // P/L Summary
      activePLFilter: 'today',
      plFilters: [
        { key: 'today', label: 'Today' },
        { key: 'week', label: 'Week' },
        { key: 'month', label: 'Month' },
        { key: 'custom', label: 'Custom' }
      ],
      customDateFrom: '',
      customDateTo: '',
      plHistory: [],
      plSummary: {
        trades: 0,
        grossProfit: 0,
        grossLoss: 0,
        commission: 0,
        swap: 0,
        netProfit: 0
      }
    }
  },
  computed: {
    totalNetProfit() {
      return this.openPositions.reduce((sum, p) => sum + (p.net_profit ?? (p.profit + (p.swap || 0) + (p.commission || 0))), 0)
    },
    totalSwap() {
      return this.openPositions.reduce((sum, p) => sum + (p.swap || 0), 0)
    },
    totalCommission() {
      return this.openPositions.reduce((sum, p) => sum + (p.commission || 0), 0)
    }
  },
  mounted() {
    // Set default custom dates
    const today = new Date()
    this.customDateTo = today.toISOString().split('T')[0]
    const weekAgo = new Date(today)
    weekAgo.setDate(weekAgo.getDate() - 7)
    this.customDateFrom = weekAgo.toISOString().split('T')[0]

    this.loadData()
    this.loadPLSummary()
    this.refreshInterval = setInterval(this.loadData, 5000)
  },
  beforeUnmount() {
    clearInterval(this.refreshInterval)
  },
  methods: {
    formatMoney(value) {
      if (value === null || value === undefined) return '—'
      return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: this.currency,
        minimumFractionDigits: 2
      }).format(value)
    },

    formatPrice(value) {
      if (value === null || value === undefined) return '—'
      // Use 2 decimals for XAUUSD/BTCUSD, 3 for JPY, 5 for others
      const str = String(value)
      const decimals = str.includes('.') ? str.split('.')[1]?.length || 2 : 2
      return value.toFixed(Math.min(decimals, 5))
    },

    formatTime(timestamp) {
      if (!timestamp) return '—'
      return new Date(timestamp * 1000).toLocaleString('it-IT', {
        day: '2-digit', month: '2-digit',
        hour: '2-digit', minute: '2-digit'
      })
    },

    getDaysForFilter() {
      switch (this.activePLFilter) {
        case 'today': return 1
        case 'week': return 7
        case 'month': return 30
        case 'custom': return null // handled separately
        default: return 1
      }
    },

    setPLFilter(key) {
      this.activePLFilter = key
      this.loadPLSummary()
    },

    async loadPLSummary() {
      let params = {}

      if (this.activePLFilter === 'custom') {
        if (!this.customDateFrom || !this.customDateTo) return
        // Calculate days from custom range
        const from = new Date(this.customDateFrom)
        const to = new Date(this.customDateTo)
        const diffDays = Math.ceil((to - from) / (1000 * 60 * 60 * 24)) + 1
        params.days = diffDays
      } else {
        params.days = this.getDaysForFilter()
      }

      try {
        const res = await axios.get('/api/history', { params, timeout: 3000 })
        if (res.data.success) {
          this.plHistory = res.data.data
          this.calculatePLSummary(res.data.data)
          return
        }
      } catch {
        // Use mock data
        this.plHistory = getMockHistory()
      }

      this.calculatePLSummary(this.plHistory)
    },

    calculatePLSummary(deals) {
      // For custom filter, apply client-side date filtering
      let filtered = deals
      if (this.activePLFilter === 'custom' && this.customDateFrom && this.customDateTo) {
        const fromTs = new Date(this.customDateFrom).getTime() / 1000
        const toTs = new Date(this.customDateTo + 'T23:59:59').getTime() / 1000
        filtered = deals.filter(d => d.time >= fromTs && d.time <= toTs)
      } else if (this.activePLFilter === 'today') {
        const todayStart = new Date()
        todayStart.setHours(0, 0, 0, 0)
        const todayTs = todayStart.getTime() / 1000
        filtered = deals.filter(d => d.time >= todayTs)
      }

      let grossProfit = 0
      let grossLoss = 0
      let commission = 0
      let swap = 0

      for (const d of filtered) {
        if (d.profit > 0) grossProfit += d.profit
        else grossLoss += d.profit
        commission += d.commission || 0
        swap += d.swap || 0
      }

      this.plSummary = {
        trades: filtered.length,
        grossProfit: grossProfit,
        grossLoss: grossLoss,
        commission: commission,
        swap: swap,
        netProfit: grossProfit + grossLoss + commission + swap
      }
    },

    async loadData() {
      this.isLoading = true

      // Load account info
      try {
        const res = await axios.get('/api/balance', { timeout: 3000 })
        if (res.data.success) {
          const d = res.data.data
          this.balance = d.balance
          this.equity = d.equity
          this.freeMargin = d.margin_free
          this.currency = d.currency || 'USD'
          this.$emit('account-loaded', d)
        }
      } catch {
        const mock = getMockAccount()
        this.balance = mock.balance
        this.equity = mock.equity
        this.freeMargin = mock.margin_free
        this.currency = mock.currency
        this.$emit('account-loaded', mock)
      }

      // Load open positions
      try {
        const res = await axios.get('/api/positions', { timeout: 3000 })
        if (res.data.success) {
          this.openPositions = res.data.data
        }
      } catch {
        this.openPositions = getMockPositions()
      }

      this.isLoading = false
    },

    async loadHistory() {
      if (this.historyTrades.length > 0) return

      try {
        const res = await axios.get('/api/history', { params: { days: 30 }, timeout: 3000 })
        if (res.data.success) {
          this.historyTrades = res.data.data
        }
      } catch {
        this.historyTrades = getMockHistory()
      }
    },

    refreshData() {
      this.historyTrades = []
      this.loadData()
      this.loadPLSummary()
      if (this.activeTab === 'history') {
        this.loadHistory()
      }
    }
  }
}
</script>

<style scoped>
.dashboard {
  display: flex;
  flex-direction: column;
  gap: 12px;
  flex-shrink: 0;
}

/* ===== STAT CARDS ===== */
.stats-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 10px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 16px;
  background: var(--bg-card);
  backdrop-filter: blur(12px);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  transition: all 0.3s ease;
}

.stat-card:hover {
  border-color: var(--border-glow);
  box-shadow: var(--shadow-glow);
  transform: translateY(-1px);
}

.stat-card.profit { border-color: rgba(38, 166, 154, 0.25); }
.stat-card.loss { border-color: rgba(239, 83, 80, 0.25); }

.stat-icon { font-size: 22px; flex-shrink: 0; }

.stat-content {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}

.stat-label {
  font-size: 11px;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  font-weight: 500;
}

.stat-value {
  font-family: var(--font-mono);
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.text-profit { color: var(--color-profit) !important; }
.text-loss { color: var(--color-loss) !important; }

/* ===== P/L SUMMARY ===== */
.pl-summary {
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  overflow: hidden;
}

.pl-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 14px;
  background: var(--bg-tertiary);
  border-bottom: 1px solid var(--border-color);
  flex-wrap: wrap;
  gap: 8px;
}

.pl-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  font-weight: 600;
  color: var(--text-primary);
}

.pl-title-icon { font-size: 15px; }

.pl-filters {
  display: flex;
  align-items: center;
  gap: 4px;
}

.pl-filter-btn {
  font-family: var(--font-sans);
  font-size: 11px;
  font-weight: 500;
  padding: 4px 12px;
  background: var(--bg-primary);
  color: var(--text-secondary);
  border: 1px solid transparent;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.2s;
}

.pl-filter-btn:hover {
  color: var(--text-primary);
  border-color: var(--border-color);
}

.pl-filter-btn.active {
  color: var(--accent-primary);
  background: rgba(0, 210, 255, 0.08);
  border-color: rgba(0, 210, 255, 0.3);
}

.custom-range {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-left: 8px;
}

.date-input {
  font-family: var(--font-mono);
  font-size: 11px;
  padding: 3px 8px;
  background: var(--bg-primary);
  color: var(--text-primary);
  border: 1px solid var(--border-color);
  border-radius: 4px;
  outline: none;
  transition: border-color 0.2s;
}

.date-input:focus {
  border-color: var(--accent-primary);
}

.date-sep {
  color: var(--text-muted);
  font-size: 12px;
}

/* Color scheme fix for date picker icons */
.date-input::-webkit-calendar-picker-indicator {
  filter: invert(0.7);
}

.pl-stats {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 1px;
  padding: 1px;
}

.pl-stat-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  padding: 12px 8px;
  background: var(--bg-primary);
}

.pl-stat-card.highlight {
  background: var(--bg-tertiary);
}

.pl-stat-card.highlight.profit { background: var(--color-profit-bg); }
.pl-stat-card.highlight.loss { background: var(--color-loss-bg); }

.pl-stat-label {
  font-size: 10px;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.3px;
  font-weight: 500;
}

.pl-stat-value {
  font-family: var(--font-mono);
  font-size: 13px;
  font-weight: 600;
  color: var(--text-primary);
}

.pl-stat-value.big {
  font-size: 15px;
}

.muted { color: var(--text-muted) !important; }

/* ===== TABLE CONTAINER ===== */
.table-container {
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  overflow: hidden;
}

.table-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 14px;
  border-bottom: 1px solid var(--border-color);
  background: var(--bg-tertiary);
}

.tabs { display: flex; gap: 0; }

.tab {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 10px 16px;
  font-size: 12px;
  font-weight: 500;
  color: var(--text-secondary);
  background: transparent;
  border: none;
  border-bottom: 2px solid transparent;
  cursor: pointer;
  transition: all 0.2s;
  font-family: var(--font-sans);
}

.tab:hover { color: var(--text-primary); }

.tab.active {
  color: var(--accent-primary);
  border-bottom-color: var(--accent-primary);
}

.tab-dot { width: 6px; height: 6px; border-radius: 50%; }
.open-dot { background: var(--color-profit); }
.history-dot { background: var(--accent-secondary); }

.tab-badge {
  font-family: var(--font-mono);
  font-size: 10px;
  font-weight: 600;
  padding: 1px 6px;
  background: var(--bg-primary);
  border-radius: 10px;
  color: var(--text-secondary);
}

.refresh-btn {
  padding: 6px 10px;
  background: transparent;
  border: 1px solid var(--border-color);
  border-radius: var(--radius-sm);
  cursor: pointer;
  font-size: 14px;
  transition: all 0.3s;
}

.refresh-btn:hover {
  border-color: var(--accent-primary);
  box-shadow: 0 0 8px rgba(0, 210, 255, 0.15);
}

.refresh-btn.spinning { animation: spin 1s linear infinite; }

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

/* ===== DATA TABLE ===== */
.table-scroll {
  overflow-x: auto;
  max-height: 280px;
  overflow-y: auto;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 12px;
}

.data-table thead { position: sticky; top: 0; z-index: 5; }

.data-table th {
  padding: 8px 12px;
  text-align: left;
  font-size: 10px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  color: var(--text-muted);
  background: var(--bg-tertiary);
  border-bottom: 1px solid var(--border-color);
  white-space: nowrap;
}

.data-table td {
  padding: 8px 12px;
  border-bottom: 1px solid rgba(48, 54, 61, 0.3);
  white-space: nowrap;
}

.trade-row { transition: background 0.15s; }
.trade-row:hover { background: var(--bg-hover); }

.totals-row {
  background: var(--bg-tertiary);
  border-top: 2px solid var(--border-color);
}

.totals-label {
  text-align: right;
  font-weight: 600;
  color: var(--text-secondary);
  padding-right: 16px !important;
}

.totals-value { font-weight: 700 !important; }

.mono { font-family: var(--font-mono); font-size: 12px; }

.symbol-badge {
  font-family: var(--font-mono);
  font-weight: 600;
  font-size: 12px;
  color: var(--accent-primary);
}

.type-badge {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 3px;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.5px;
}

.type-badge.buy { color: var(--color-profit); background: var(--color-profit-bg); }
.type-badge.sell { color: var(--color-loss); background: var(--color-loss-bg); }
.profit-cell { font-weight: 600; }

/* ===== EMPTY STATE ===== */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px 20px;
  gap: 6px;
}

.empty-icon { font-size: 32px; margin-bottom: 4px; }
.empty-text { font-size: 14px; font-weight: 500; color: var(--text-secondary); }
.empty-sub { font-size: 12px; color: var(--text-muted); }

/* ===== RESPONSIVE ===== */
@media (max-width: 900px) {
  .stats-row { grid-template-columns: repeat(2, 1fr); }
  .pl-stats { grid-template-columns: repeat(3, 1fr); }
  .pl-header { flex-direction: column; align-items: flex-start; }
}

@media (max-width: 500px) {
  .stats-row { grid-template-columns: 1fr; }
  .stat-card { padding: 10px 14px; }
  .stat-value { font-size: 14px; }
  .pl-stats { grid-template-columns: repeat(2, 1fr); }
  .data-table th, .data-table td { padding: 6px 8px; }
}
</style>
