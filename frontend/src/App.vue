<template>
  <div class="app">
    <!-- TOP BAR -->
    <header class="topbar">
      <div class="topbar-left">
        <div class="logo">
          <img class="logo-icon" src="/src/assets/logo.jpg" alt="Logo" />
          <span class="logo-text">QuantumFX</span>
          <span class="logo-sub">Dashboard</span>
        </div>
      </div>
      <div class="topbar-center">
        <div class="connection-status" :class="{ connected: isConnected, disconnected: !isConnected }">
          <span class="status-dot"></span>
          <span>{{ isConnected ? 'Connected' : 'Disconnected' }}</span>
        </div>
      </div>
      <div class="topbar-right">
        <div class="account-info" v-if="accountName">
          <span class="account-icon">👤</span>
          <span class="account-name">{{ accountName }}</span>
        </div>
        <div class="clock">
          <span class="clock-icon">🕐</span>
          <span class="clock-time">{{ currentTime }}</span>
        </div>
      </div>
    </header>

    <!-- MAIN CONTENT -->
    <main class="main-content">
      <TradingChart 
        @connection-status="handleConnectionStatus"
      />
      <Dashboard 
        @account-loaded="handleAccountLoaded"
        :is-connected="isConnected"
      />
    </main>

    <!-- FOOTER -->
    <footer class="footer">
      <span>MT5 Trading Dashboard</span>
      <span class="footer-sep">•</span>
      <span>Powered by MetaTrader 5</span>
    </footer>
  </div>
</template>

<script>
import TradingChart from './components/TradingChart.vue'
import Dashboard from './components/Dashboard.vue'

export default {
  name: 'App',
  components: { TradingChart, Dashboard },
  data() {
    return {
      currentTime: '',
      accountName: '',
      isConnected: false,
      clockInterval: null
    }
  },
  mounted() {
    this.updateClock()
    this.clockInterval = setInterval(this.updateClock, 1000)
  },
  beforeUnmount() {
    clearInterval(this.clockInterval)
  },
  methods: {
    updateClock() {
      const now = new Date()
      this.currentTime = now.toLocaleTimeString('it-IT', { hour: '2-digit', minute: '2-digit', second: '2-digit' })
    },
    handleAccountLoaded(account) {
      if (account && account.name) {
        this.accountName = account.name
        this.isConnected = true
      }
    },
    handleConnectionStatus(status) {
      this.isConnected = status
    }
  }
}
</script>

<style>
/* ===== GLOBAL RESET & VARIABLES ===== */
*,
*::before,
*::after {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

:root {
  /* Background Colors */
  --bg-primary: #0d1117;
  --bg-secondary: #161b22;
  --bg-tertiary: #1c2333;
  --bg-card: rgba(22, 27, 34, 0.8);
  --bg-hover: rgba(48, 54, 61, 0.5);

  /* Accent Colors */
  --accent-primary: #00d2ff;
  --accent-secondary: #7b68ee;
  --accent-gradient: linear-gradient(135deg, #00d2ff 0%, #7b68ee 100%);

  /* Profit/Loss Colors */
  --color-profit: #26a69a;
  --color-loss: #ef5350;
  --color-profit-bg: rgba(38, 166, 154, 0.12);
  --color-loss-bg: rgba(239, 83, 80, 0.12);

  /* Text Colors */
  --text-primary: #e6edf3;
  --text-secondary: #8b949e;
  --text-muted: #484f58;

  /* Borders */
  --border-color: rgba(48, 54, 61, 0.6);
  --border-glow: rgba(0, 210, 255, 0.15);

  /* Shadows */
  --shadow-sm: 0 1px 3px rgba(0, 0, 0, 0.3);
  --shadow-md: 0 4px 12px rgba(0, 0, 0, 0.4);
  --shadow-lg: 0 8px 30px rgba(0, 0, 0, 0.5);
  --shadow-glow: 0 0 20px rgba(0, 210, 255, 0.1);

  /* Typography */
  --font-sans: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
  --font-mono: 'JetBrains Mono', 'Fira Code', monospace;

  /* Sizing */
  --topbar-height: 52px;
  --footer-height: 32px;
  --radius-sm: 6px;
  --radius-md: 10px;
  --radius-lg: 14px;
}

html, body {
  min-height: 100%;
  font-family: var(--font-sans);
  background: var(--bg-primary);
  color: var(--text-primary);
  overflow-x: hidden;
  -webkit-overflow-scrolling: touch;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

#app {
  min-height: 100%;
}

/* Scrollbar */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: var(--bg-primary); }
::-webkit-scrollbar-thumb { background: var(--text-muted); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: var(--text-secondary); }

/* ===== APP LAYOUT ===== */
.app {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  background: var(--bg-primary);
}

/* ===== TOP BAR ===== */
.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: var(--topbar-height);
  padding: 0 20px;
  background: var(--bg-secondary);
  border-bottom: 1px solid var(--border-color);
  flex-shrink: 0;
  z-index: 100;
}

.topbar-left, .topbar-center, .topbar-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.topbar-right {
  gap: 20px;
}

.logo {
  display: flex;
  align-items: center;
  gap: 8px;
}

.logo-icon {
  height: 28px;
  width: 28px;
  border-radius: 6px;
  object-fit: contain;
}

.logo-text {
  font-size: 18px;
  font-weight: 700;
  background: var(--accent-gradient);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  letter-spacing: -0.5px;
}

.logo-sub {
  font-size: 13px;
  color: var(--text-secondary);
  font-weight: 400;
}

.connection-status {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  font-weight: 500;
  padding: 4px 12px;
  border-radius: 20px;
  transition: all 0.3s ease;
}

.connection-status.connected {
  color: var(--color-profit);
  background: var(--color-profit-bg);
}

.connection-status.disconnected {
  color: var(--color-loss);
  background: var(--color-loss-bg);
}

.status-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  animation: pulse 2s infinite;
}

.connected .status-dot {
  background: var(--color-profit);
  box-shadow: 0 0 6px var(--color-profit);
}

.disconnected .status-dot {
  background: var(--color-loss);
  box-shadow: 0 0 6px var(--color-loss);
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}

.account-info {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: var(--text-secondary);
}

.account-icon {
  font-size: 14px;
}

.account-name {
  font-weight: 500;
  color: var(--text-primary);
}

.clock {
  display: flex;
  align-items: center;
  gap: 6px;
  font-family: var(--font-mono);
  font-size: 13px;
  color: var(--text-secondary);
}

.clock-icon {
  font-size: 13px;
}

/* ===== MAIN CONTENT ===== */
.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow-x: hidden;
  overflow-y: auto;
  -webkit-overflow-scrolling: touch;
  padding: 12px;
  gap: 12px;
}

/* ===== FOOTER ===== */
.footer {
  display: flex;
  align-items: center;
  justify-content: center;
  height: var(--footer-height);
  font-size: 11px;
  color: var(--text-muted);
  background: var(--bg-secondary);
  border-top: 1px solid var(--border-color);
  gap: 8px;
  flex-shrink: 0;
}

.footer-sep {
  color: var(--border-color);
}

/* ===== RESPONSIVE ===== */
@media (max-width: 768px) {
  .topbar { padding: 0 12px; }
  .topbar-center { display: none; }
  .logo-sub { display: none; }
  .account-info { display: none; }
  .main-content { padding: 8px; gap: 8px; }
}
</style>
