<template>
  <div class="chart-container">
    <!-- Chart Header -->
    <div class="chart-header">
      <div class="chart-controls">
        <!-- Symbol Selector -->
        <div class="control-group">
          <select v-model="selectedSymbol" @change="loadCandles" class="select-control">
            <option v-for="s in symbols" :key="s" :value="s">{{ s }}</option>
          </select>
        </div>

        <!-- Timeframe Selector -->
        <div class="timeframe-group">
          <button 
            v-for="tf in timeframes" 
            :key="tf" 
            :class="['tf-btn', { active: selectedTimeframe === tf }]"
            @click="selectTimeframe(tf)"
          >
            {{ tf }}
          </button>
        </div>
      </div>

      <div class="chart-info">
        <div class="ohlc-display" v-if="lastCandle">
          <span class="ohlc-label">O</span><span class="ohlc-value">{{ lastCandle.open?.toFixed(5) }}</span>
          <span class="ohlc-label">H</span><span class="ohlc-value high">{{ lastCandle.high?.toFixed(5) }}</span>
          <span class="ohlc-label">L</span><span class="ohlc-value low">{{ lastCandle.low?.toFixed(5) }}</span>
          <span class="ohlc-label">C</span><span :class="['ohlc-value', lastCandle.close >= lastCandle.open ? 'high' : 'low']">{{ lastCandle.close?.toFixed(5) }}</span>
        </div>
      </div>
    </div>

    <!-- Chart Area -->
    <div ref="chartContainer" class="chart-area"></div>
  </div>
</template>

<script>
import { createChart } from 'lightweight-charts'
import axios from 'axios'

// Mock candlestick data generator for when API is not available
function generateMockCandles(count = 300) {
  const candles = []
  let baseTime = Math.floor(Date.now() / 1000) - count * 3600
  let price = 1.08500 + Math.random() * 0.02

  for (let i = 0; i < count; i++) {
    const volatility = 0.0003 + Math.random() * 0.001
    const open = price
    const direction = Math.random() > 0.48 ? 1 : -1
    const close = open + direction * volatility * (0.5 + Math.random())
    const high = Math.max(open, close) + Math.random() * volatility * 0.8
    const low = Math.min(open, close) - Math.random() * volatility * 0.8

    candles.push({
      time: baseTime + i * 3600,
      open: parseFloat(open.toFixed(5)),
      high: parseFloat(high.toFixed(5)),
      low: parseFloat(low.toFixed(5)),
      close: parseFloat(close.toFixed(5))
    })

    price = close + (Math.random() - 0.48) * 0.0002
  }

  return candles
}

// Mock open positions for trade markers
function generateMockTrades() {
  return [
    { ticket: 10001, symbol: 'EURUSD', type: 'BUY', volume: 0.1, price_open: 1.08850, price_current: 1.09020, profit: 17.00, time: Math.floor(Date.now() / 1000) - 7200 },
    { ticket: 10002, symbol: 'EURUSD', type: 'SELL', volume: 0.05, price_open: 1.09100, price_current: 1.09020, profit: 4.00, time: Math.floor(Date.now() / 1000) - 3600 },
    { ticket: 10003, symbol: 'GBPUSD', type: 'BUY', volume: 0.2, price_open: 1.26340, price_current: 1.26500, profit: 32.00, time: Math.floor(Date.now() / 1000) - 14400 },
  ]
}

export default {
  name: 'TradingChart',
  emits: ['connection-status'],
  data() {
    return {
      chart: null,
      candleSeries: null,
      selectedSymbol: 'EURUSD',
      selectedTimeframe: 'H1',
      symbols: ['EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD', 'USDCAD', 'XAUUSD', 'BTCUSD'],
      timeframes: ['M1', 'M5', 'M15', 'M30', 'H1', 'H4', 'D1'],
      lastCandle: null,
      tradeMarkers: [],
      resizeObserver: null,
      refreshInterval: null
    }
  },
  mounted() {
    this.initChart()
    this.loadCandles()
    // Auto-refresh candles every 10 seconds
    this.refreshInterval = setInterval(() => this.loadCandles(), 10000)
  },
  beforeUnmount() {
    if (this.refreshInterval) {
      clearInterval(this.refreshInterval)
    }
    if (this.resizeObserver) {
      this.resizeObserver.disconnect()
    }
    if (this.chart) {
      this.chart.remove()
    }
  },
  methods: {
    initChart() {
      const container = this.$refs.chartContainer

      this.chart = createChart(container, {
        layout: {
          background: { type: 'solid', color: '#0d1117' },
          textColor: '#8b949e',
          fontFamily: "'Inter', sans-serif",
          fontSize: 11
        },
        grid: {
          vertLines: { color: 'rgba(48, 54, 61, 0.3)' },
          horzLines: { color: 'rgba(48, 54, 61, 0.3)' }
        },
        crosshair: {
          mode: 0,
          vertLine: {
            color: 'rgba(0, 210, 255, 0.3)',
            width: 1,
            style: 2,
            labelBackgroundColor: '#161b22'
          },
          horzLine: {
            color: 'rgba(0, 210, 255, 0.3)',
            width: 1,
            style: 2,
            labelBackgroundColor: '#161b22'
          }
        },
        rightPriceScale: {
          borderColor: 'rgba(48, 54, 61, 0.6)',
          scaleMargins: { top: 0.1, bottom: 0.1 }
        },
        timeScale: {
          borderColor: 'rgba(48, 54, 61, 0.6)',
          timeVisible: true,
          secondsVisible: false,
          rightOffset: 5,
          barSpacing: 8
        },
        handleScale: { mouseWheel: true, pinch: true },
        handleScroll: { mouseWheel: true, pressedMouseMove: true }
      })

      this.candleSeries = this.chart.addCandlestickSeries({
        upColor: '#26a69a',
        downColor: '#ef5350',
        borderUpColor: '#26a69a',
        borderDownColor: '#ef5350',
        wickUpColor: '#26a69a',
        wickDownColor: '#ef5350'
      })

      // Responsive resize
      this.resizeObserver = new ResizeObserver(() => {
        if (this.chart && container) {
          this.chart.applyOptions({
            width: container.clientWidth,
            height: container.clientHeight
          })
        }
      })
      this.resizeObserver.observe(container)
    },

    selectTimeframe(tf) {
      this.selectedTimeframe = tf
      this.loadCandles()
    },

    async loadCandles() {
      try {
        const res = await axios.get('/api/candles', {
          params: {
            symbol: this.selectedSymbol,
            timeframe: this.selectedTimeframe,
            count: 500
          },
          timeout: 3000
        })

        if (res.data.success && res.data.data.length > 0) {
          this.candleSeries.setData(res.data.data)
          this.lastCandle = res.data.data[res.data.data.length - 1]
          this.$emit('connection-status', true)
          this.loadTradeMarkers()
          return
        }
      } catch (err) {
        console.log('API not available, using mock data:', err.message)
        this.$emit('connection-status', false)
      }

      // Fallback to mock data
      const mockData = generateMockCandles(300)
      this.candleSeries.setData(mockData)
      this.lastCandle = mockData[mockData.length - 1]
      this.addMockTradeMarkers()
    },

    symbolMatches(tradeSymbol, chartSymbol) {
      // Flexible match: handles MT5 suffixes like EURUSDm, EURUSD.i, etc.
      const cleanTrade = tradeSymbol.replace(/[^A-Za-z0-9]/g, '').toUpperCase()
      const cleanChart = chartSymbol.replace(/[^A-Za-z0-9]/g, '').toUpperCase()
      return cleanTrade.includes(cleanChart) || cleanChart.includes(cleanTrade)
    },

    async loadTradeMarkers() {
      try {
        const res = await axios.get('/api/positions', { timeout: 3000 })
        if (res.data.success && res.data.data.length > 0) {
          const markers = res.data.data
            .filter(t => this.symbolMatches(t.symbol, this.selectedSymbol))
            .map(t => ({
              time: t.time,
              position: t.type === 'BUY' ? 'belowBar' : 'aboveBar',
              color: t.type === 'BUY' ? '#26a69a' : '#ef5350',
              shape: t.type === 'BUY' ? 'arrowUp' : 'arrowDown',
              text: `${t.type} ${t.volume}`
            }))
            .sort((a, b) => a.time - b.time)

          this.candleSeries.setMarkers(markers)
        } else {
          this.candleSeries.setMarkers([])
        }
      } catch (err) {
        // Silently fail for markers
      }
    },

    addMockTradeMarkers() {
      const mockTrades = generateMockTrades()
      const markers = mockTrades
        .filter(t => this.symbolMatches(t.symbol, this.selectedSymbol))
        .map(t => ({
          time: t.time,
          position: t.type === 'BUY' ? 'belowBar' : 'aboveBar',
          color: t.type === 'BUY' ? '#26a69a' : '#ef5350',
          shape: t.type === 'BUY' ? 'arrowUp' : 'arrowDown',
          text: `${t.type} ${t.volume}`
        }))
        .sort((a, b) => a.time - b.time)

      // Always set markers (empty array clears them)
      this.candleSeries.setMarkers(markers)
    }
  }
}
</script>

<style scoped>
.chart-container {
  flex: 1;
  min-height: 300px;
  display: flex;
  flex-direction: column;
  background: var(--bg-secondary);
  border-radius: var(--radius-md);
  border: 1px solid var(--border-color);
  overflow: hidden;
}

/* ===== CHART HEADER ===== */
.chart-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 8px 14px;
  background: var(--bg-tertiary);
  border-bottom: 1px solid var(--border-color);
  flex-shrink: 0;
}

.chart-controls {
  display: flex;
  align-items: center;
  gap: 12px;
}

.select-control {
  font-family: var(--font-mono);
  font-size: 13px;
  font-weight: 600;
  padding: 5px 12px;
  background: var(--bg-secondary);
  color: var(--accent-primary);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-sm);
  cursor: pointer;
  outline: none;
  transition: all 0.2s;
  appearance: none;
  -webkit-appearance: none;
  padding-right: 28px;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='6'%3E%3Cpath d='M0 0l5 6 5-6z' fill='%238b949e'/%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: right 10px center;
}

.select-control:hover {
  border-color: var(--accent-primary);
}

.select-control option {
  background: var(--bg-secondary);
  color: var(--text-primary);
}

.timeframe-group {
  display: flex;
  gap: 2px;
  background: var(--bg-primary);
  padding: 2px;
  border-radius: var(--radius-sm);
}

.tf-btn {
  font-family: var(--font-mono);
  font-size: 11px;
  font-weight: 500;
  padding: 4px 10px;
  background: transparent;
  color: var(--text-secondary);
  border: none;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.2s;
}

.tf-btn:hover {
  color: var(--text-primary);
  background: var(--bg-hover);
}

.tf-btn.active {
  color: var(--accent-primary);
  background: var(--bg-tertiary);
  box-shadow: 0 0 8px rgba(0, 210, 255, 0.15);
}

/* ===== OHLC DISPLAY ===== */
.ohlc-display {
  display: flex;
  align-items: center;
  gap: 6px;
  font-family: var(--font-mono);
  font-size: 12px;
}

.ohlc-label {
  color: var(--text-muted);
  font-weight: 600;
  font-size: 10px;
}

.ohlc-value {
  color: var(--text-secondary);
  margin-right: 4px;
}

.ohlc-value.high {
  color: var(--color-profit);
}

.ohlc-value.low {
  color: var(--color-loss);
}

/* ===== CHART AREA ===== */
.chart-area {
  flex: 1;
  width: 100%;
  min-height: 0;
}

/* ===== RESPONSIVE ===== */
@media (max-width: 768px) {
  .chart-header {
    flex-direction: column;
    gap: 8px;
    padding: 8px 10px;
  }
  .ohlc-display { display: none; }
  .timeframe-group { flex-wrap: wrap; }
  .tf-btn { padding: 4px 8px; font-size: 10px; }
}
</style>
