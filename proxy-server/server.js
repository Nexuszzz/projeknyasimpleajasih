import express from 'express'
import { WebSocketServer } from 'ws'
import mqtt from 'mqtt'
import cors from 'cors'
import { config } from 'dotenv'
import { fileURLToPath } from 'url'
import { dirname, join } from 'path'
import { readdir, readFile, stat } from 'fs/promises'
import { existsSync } from 'fs'

const __filename = fileURLToPath(import.meta.url)
const __dirname = dirname(__filename)

// Load environment variables
config()

const PORT = process.env.PORT || 8080
const MQTT_HOST = process.env.MQTT_HOST || 'localhost'
const MQTT_PORT = process.env.MQTT_PORT || 1883
const MQTT_USERNAME = process.env.MQTT_USERNAME || ''
const MQTT_PASSWORD = process.env.MQTT_PASSWORD || ''
const TOPIC_EVENT = process.env.TOPIC_EVENT || 'lab/zaks/event'
const TOPIC_LOG = process.env.TOPIC_LOG || 'lab/zaks/log'
const TOPIC_STATUS = process.env.TOPIC_STATUS || 'lab/zaks/status'
const TOPIC_ALERT = process.env.TOPIC_ALERT || 'lab/zaks/alert'
const TOPIC_ALL = 'lab/zaks/#'

// Path to zakaiot project (fire detection images and logs)
const ZAKAIOT_PATH = 'D:\\zakaiot'
const DETECTIONS_PATH = join(ZAKAIOT_PATH, 'detections')
const LOGS_PATH = join(ZAKAIOT_PATH, 'logs')

// Create Express app
const app = express()
app.use(cors())
app.use(express.json())

// Health check endpoint
app.get('/health', (req, res) => {
  res.json({
    status: 'ok',
    mqtt: mqttClient?.connected ? 'connected' : 'disconnected',
    clients: wsClients.size,
  })
})

// ========== Fire Detection API Endpoints ==========

// Get fire detection images
app.get('/api/fire-detections', async (req, res) => {
  try {
    if (!existsSync(DETECTIONS_PATH)) {
      return res.json({ detections: [], total: 0 })
    }

    const limit = parseInt(req.query.limit) || 50
    const offset = parseInt(req.query.offset) || 0

    // Read all files from detections directory
    const files = await readdir(DETECTIONS_PATH)
    
    // Filter only fire detection images (fire_*.jpg)
    const fireImages = files.filter(f => f.startsWith('fire_') && f.endsWith('.jpg'))
    
    // Get file stats and sort by modification time (newest first)
    const filesWithStats = await Promise.all(
      fireImages.map(async (filename) => {
        const filePath = join(DETECTIONS_PATH, filename)
        const stats = await stat(filePath)
        
        // Extract timestamp from filename: fire_20251027_080427.jpg
        const parts = filename.replace('.jpg', '').split('_')
        let timestamp = null
        if (parts.length >= 3) {
          const datePart = parts[parts.length - 2]
          const timePart = parts[parts.length - 1]
          if (datePart.length === 8 && timePart.length === 6) {
            timestamp = `${datePart.slice(0,4)}-${datePart.slice(4,6)}-${datePart.slice(6,8)} ${timePart.slice(0,2)}:${timePart.slice(2,4)}:${timePart.slice(4,6)}`
          }
        }
        
        return {
          filename,
          path: `/api/fire-detections/${filename}`,
          size: stats.size,
          timestamp: timestamp || stats.mtime.toISOString(),
          mtime: stats.mtimeMs
        }
      })
    )
    
    // Sort by modification time (newest first)
    filesWithStats.sort((a, b) => b.mtime - a.mtime)
    
    // Paginate
    const total = filesWithStats.length
    const paginated = filesWithStats.slice(offset, offset + limit)
    
    res.json({
      detections: paginated,
      total,
      offset,
      limit
    })
  } catch (error) {
    console.error('Error reading fire detections:', error)
    res.status(500).json({ error: 'Failed to read fire detections' })
  }
})

// Serve individual fire detection image
app.get('/api/fire-detections/:filename', async (req, res) => {
  try {
    const filename = req.params.filename
    const filePath = join(DETECTIONS_PATH, filename)
    
    if (!existsSync(filePath)) {
      return res.status(404).json({ error: 'Image not found' })
    }
    
    res.sendFile(filePath)
  } catch (error) {
    console.error('Error serving fire detection image:', error)
    res.status(500).json({ error: 'Failed to serve image' })
  }
})

// Get fire detection statistics
app.get('/api/fire-stats', async (req, res) => {
  try {
    if (!existsSync(DETECTIONS_PATH)) {
      return res.json({
        total_detections: 0,
        recent_detections_24h: 0,
        detections_by_date: {}
      })
    }

    const files = await readdir(DETECTIONS_PATH)
    const fireImages = files.filter(f => f.startsWith('fire_') && f.endsWith('.jpg'))
    
    // Count detections by date
    const detectionsByDate = {}
    let recent24h = 0
    const now = Date.now()
    const yesterday = now - (24 * 60 * 60 * 1000)
    
    for (const filename of fireImages) {
      const filePath = join(DETECTIONS_PATH, filename)
      const stats = await stat(filePath)
      
      // Check if file is from last 24 hours
      if (stats.mtimeMs > yesterday) {
        recent24h++
      }
      
      // Extract date from filename
      const parts = filename.split('_')
      if (parts.length >= 2) {
        const datePart = parts[1]
        if (datePart.length === 8) {
          const date = `${datePart.slice(0,4)}-${datePart.slice(4,6)}-${datePart.slice(6,8)}`
          detectionsByDate[date] = (detectionsByDate[date] || 0) + 1
        }
      }
    }
    
    res.json({
      total_detections: fireImages.length,
      recent_detections_24h: recent24h,
      detections_by_date: detectionsByDate
    })
  } catch (error) {
    console.error('Error getting fire stats:', error)
    res.status(500).json({ error: 'Failed to get fire stats' })
  }
})

// Get fire detection logs
app.get('/api/fire-logs', async (req, res) => {
  try {
    if (!existsSync(LOGS_PATH)) {
      return res.json({ logs: [], total: 0 })
    }

    const files = await readdir(LOGS_PATH)
    const logFiles = files.filter(f => f.endsWith('.log'))
    
    if (logFiles.length === 0) {
      return res.json({ logs: [], total: 0 })
    }
    
    // Get the most recent log file
    const filesWithStats = await Promise.all(
      logFiles.map(async (filename) => {
        const filePath = join(LOGS_PATH, filename)
        const stats = await stat(filePath)
        return { filename, filePath, mtime: stats.mtimeMs }
      })
    )
    
    filesWithStats.sort((a, b) => b.mtime - a.mtime)
    const latestLog = filesWithStats[0]
    
    // Read log file
    const limit = parseInt(req.query.limit) || 100
    const content = await readFile(latestLog.filePath, 'utf-8')
    const lines = content.split('\n')
    
    // Get last N lines
    const recentLines = lines.slice(-limit)
    
    res.json({
      logs: recentLines,
      total: lines.length,
      log_file: latestLog.filename
    })
  } catch (error) {
    console.error('Error reading fire logs:', error)
    res.status(500).json({ error: 'Failed to read fire logs' })
  }
})

// Create HTTP server
const server = app.listen(PORT, () => {
  console.log(`🚀 Proxy server running on port ${PORT}`)
  console.log(`📡 MQTT broker: ${MQTT_HOST}:${MQTT_PORT}`)
})

// Create WebSocket server
const wss = new WebSocketServer({ server, path: '/ws' })
const wsClients = new Set()

// Connect to MQTT broker (TCP)
const mqttClient = mqtt.connect(`mqtt://${MQTT_HOST}:${MQTT_PORT}`, {
  username: MQTT_USERNAME,
  password: MQTT_PASSWORD,
  keepalive: 30,
  reconnectPeriod: 2000,
})

mqttClient.on('connect', () => {
  console.log('✅ Connected to MQTT broker')
  
  // Subscribe to all lab/zaks topics using wildcard
  mqttClient.subscribe(TOPIC_ALL, (err) => {
    if (err) {
      console.error('❌ Subscription error:', err)
    } else {
      console.log(`📥 Subscribed to: ${TOPIC_ALL}`)
      console.log(`   Topics: event, log, status, alert`)
    }
  })
})

mqttClient.on('error', (error) => {
  console.error('❌ MQTT error:', error)
})

mqttClient.on('reconnect', () => {
  console.log('🔄 MQTT reconnecting...')
})

// Relay MQTT messages to all WebSocket clients
mqttClient.on('message', (topic, payload) => {
  const payloadString = payload.toString()
  const message = {
    topic,
    payload: payloadString,
    timestamp: new Date().toISOString(),
  }

  console.log(`📨 Received from MQTT: ${topic}`)
  console.log(`   Payload: ${payloadString}`)
  console.log(`   Clients: ${wsClients.size} connected`)

  // Broadcast to all connected WebSocket clients
  let sentCount = 0
  wsClients.forEach((client) => {
    if (client.readyState === 1) { // WebSocket.OPEN = 1
      client.send(JSON.stringify(message))
      sentCount++
    }
  })
  console.log(`   ✅ Sent to ${sentCount} WebSocket clients\n`)
})

// Handle WebSocket connections
wss.on('connection', (ws) => {
  console.log('🔌 New WebSocket client connected')
  wsClients.add(ws)

  // Send connection success message
  ws.send(JSON.stringify({
    type: 'connected',
    message: 'Connected to MQTT proxy',
    timestamp: new Date().toISOString(),
  }))

  // Handle messages from WebSocket clients (commands)
  ws.on('message', (data) => {
    try {
      const message = JSON.parse(data)
      
      if (message.type === 'publish' && message.topic && message.payload) {
        console.log(`📤 Publishing to MQTT: ${message.topic}`)
        mqttClient.publish(message.topic, message.payload, { qos: 1 })
      }
    } catch (error) {
      console.error('❌ Error handling WebSocket message:', error)
    }
  })

  // Handle client disconnect
  ws.on('close', () => {
    console.log('🔌 WebSocket client disconnected')
    wsClients.delete(ws)
  })

  ws.on('error', (error) => {
    console.error('❌ WebSocket error:', error)
    wsClients.delete(ws)
  })
})

// Graceful shutdown
process.on('SIGTERM', () => {
  console.log('⏹️  Shutting down gracefully...')
  
  wss.clients.forEach((client) => {
    client.close()
  })
  
  mqttClient.end()
  server.close(() => {
    console.log('👋 Server closed')
    process.exit(0)
  })
})

console.log(`
╔═══════════════════════════════════════════════════════════╗
║          MQTT WebSocket Proxy Server                      ║
║                                                           ║
║  WebSocket endpoint: ws://localhost:${PORT}/ws              ║
║  Health check: http://localhost:${PORT}/health             ║
║                                                           ║
║  Relaying topics (lab/zaks/#):                           ║
║  - ${TOPIC_EVENT.padEnd(48)} ║
║  - ${TOPIC_LOG.padEnd(48)} ║
║  - ${TOPIC_STATUS.padEnd(48)} ║
║  - ${TOPIC_ALERT.padEnd(48)} ║
╚═══════════════════════════════════════════════════════════╝
`)
