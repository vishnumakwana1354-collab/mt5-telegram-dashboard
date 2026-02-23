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
      <div class="stat-card" :class="totalProfit >= 0 ? 'profit' : 'loss'">
        <div class="stat-icon">{{ totalProfit >= 0 ? '🟢' : '🔴' }}</div>
        <div class="stat-content">
          <span class="stat-label">Floating P/L</span>
          <span :class="['stat-value', totalProfit >= 0 ? 'text-profit' : 'text-loss']">
            {{ totalProfit >= 0 ? '+' : '' }}{{ formatMoney(totalProfit) }}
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
              <th>Profit</th>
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
              <td class="mono">{{ pos.price_open?.toFixed(5) }}</td>
              <td class="mono">{{ pos.price_current?.toFixed(5) }}</td>
              <td class="mono muted">{{ pos.sl ? pos.sl.toFixed(5) : '—' }}</td>
              <td class="mono muted">{{ pos.tp ? pos.tp.toFixed(5) : '—' }}</td>
              <td :class="['mono', 'profit-cell', pos.profit >= 0 ? 'text-profit' : 'text-loss']">
                {{ pos.profit >= 0 ? '+' : '' }}{{ pos.profit?.toFixed(2) }}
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
              <th>Profit</th>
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
              <td class="mono">{{ deal.price?.toFixed(5) }}</td>
              <td class="mono muted">{{ deal.commission?.toFixed(2) }}</td>
              <td class="mono muted">{{ deal.swap?.toFixed(2) }}</td>
              <td :class="['mono', 'profit-cell', deal.profit >= 0 ? 'text-profit' : 'text-loss']">
                {{ deal.profit >= 0 ? '+' : '' }}{{ deal.profit?.toFixed(2) }}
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
    { ticket: 10001, symbol: 'EURUSD', type: 'BUY', volume: 0.10, price_open: 1.08850, price_current: 1.09020, sl: 1.08500, tp: 1.09500, profit: 17.00, time: Math.floor(Date.now() / 1000) - 7200 },
    { ticket: 10002, symbol: 'EURUSD', type: 'SELL', volume: 0.05, price_open: 1.09100, price_current: 1.09020, sl: 1.09400, tp: 1.08700, profit: 4.00, time: Math.floor(Date.now() / 1000) - 3600 },
    { ticket: 10003, symbol: 'GBPUSD', type: 'BUY', volume: 0.20, price_open: 1.26340, price_current: 1.26500, sl: 0, tp: 0, profit: 32.00, time: Math.floor(Date.now() / 1000) - 14400 },
    { ticket: 10004, symbol: 'XAUUSD', type: 'SELL', volume: 0.01, price_open: 2045.50, price_current: 2042.30, sl: 2060.00, tp: 2020.00, profit: 3.20, time: Math.floor(Date.now() / 1000) - 1800 },
    { ticket: 10005, symbol: 'USDJPY', type: 'BUY', volume: 0.15, price_open: 150.250, price_current: 150.100, sl: 149.800, tp: 151.000, profit: -22.50, time: Math.floor(Date.now() / 1000) - 900 },
  ]
}

function getMockHistory() {
  return [
    { ticket: 9001, order: 9001, symbol: 'EURUSD', type: 'BUY', volume: 0.10, price: 1.08500, profit: 35.20, commission: -0.70, swap: -0.12, time: Math.floor(Date.now() / 1000) - 86400 },
    { ticket: 9002, order: 9002, symbol: 'GBPUSD', type: 'SELL', volume: 0.05, price: 1.26800, profit: -12.40, commission: -0.35, swap: 0.05, time: Math.floor(Date.now() / 1000) - 172800 },
    { ticket: 9003, order: 9003, symbol: 'XAUUSD', type: 'BUY', volume: 0.02, price: 2030.00, profit: 28.60, commission: -1.40, swap: -0.80, time: Math.floor(Date.now() / 1000) - 259200 },
    { ticket: 9004, order: 9004, symbol: 'EURUSD', type: 'SELL', volume: 0.20, price: 1.09200, profit: 44.00, commission: -1.40, swap: -0.24, time: Math.floor(Date.now() / 1000) - 345600 },
    { ticket: 9005, order: 9005, symbol: 'USDJPY', type: 'BUY', volume: 0.10, price: 149.800, profit: -8.30, commission: -0.50, swap: 0.15, time: Math.floor(Date.now() / 1000) - 432000 },
    { ticket: 9006, order: 9006, symbol: 'AUDUSD', type: 'SELL', volume: 0.15, price: 0.65400, profit: 18.90, commission: -0.75, swap: -0.30, time: Math.floor(Date.now() / 1000) - 518400 },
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
      refreshInterval: null
    }
  },
  computed: {
    totalProfit() {
      return this.openPositions.reduce((sum, p) => sum + (p.profit || 0), 0)
    }
  },
  mounted() {
    this.loadData()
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

    formatTime(timestamp) {
      if (!timestamp) return '—'
      return new Date(timestamp * 1000).toLocaleString('it-IT', {
        day: '2-digit', month: '2-digit',
        hour: '2-digit', minute: '2-digit'
      })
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
        // Use mock data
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
        const res = await axios.get('/api/history', { timeout: 3000 })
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

.stat-card.profit {
  border-color: rgba(38, 166, 154, 0.25);
}

.stat-card.loss {
  border-color: rgba(239, 83, 80, 0.25);
}

.stat-icon {
  font-size: 22px;
  flex-shrink: 0;
}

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

.tabs {
  display: flex;
  gap: 0;
}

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

.tab:hover {
  color: var(--text-primary);
}

.tab.active {
  color: var(--accent-primary);
  border-bottom-color: var(--accent-primary);
}

.tab-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
}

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

.refresh-btn.spinning {
  animation: spin 1s linear infinite;
}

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

.data-table thead {
  position: sticky;
  top: 0;
  z-index: 5;
}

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

.trade-row {
  transition: background 0.15s;
}

.trade-row:hover {
  background: var(--bg-hover);
}

.mono {
  font-family: var(--font-mono);
  font-size: 12px;
}

.muted {
  color: var(--text-muted);
}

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

.type-badge.buy {
  color: var(--color-profit);
  background: var(--color-profit-bg);
}

.type-badge.sell {
  color: var(--color-loss);
  background: var(--color-loss-bg);
}

.profit-cell {
  font-weight: 600;
}

/* ===== EMPTY STATE ===== */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px 20px;
  gap: 6px;
}

.empty-icon {
  font-size: 32px;
  margin-bottom: 4px;
}

.empty-text {
  font-size: 14px;
  font-weight: 500;
  color: var(--text-secondary);
}

.empty-sub {
  font-size: 12px;
  color: var(--text-muted);
}

/* ===== RESPONSIVE ===== */
@media (max-width: 900px) {
  .stats-row {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 500px) {
  .stats-row {
    grid-template-columns: 1fr;
  }
  .stat-card {
    padding: 10px 14px;
  }
  .stat-value {
    font-size: 14px;
  }
  .data-table th,
  .data-table td {
    padding: 6px 8px;
  }
}
</style>
