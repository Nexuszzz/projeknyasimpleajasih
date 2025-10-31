/**
 * WhatsApp Baileys Server for Fire Detection System
 * Supports pairing code authentication & fire alerts
 */

import 'dotenv/config';
import express from 'express';
import cors from 'cors';
import makeWASocket, {
  useMultiFileAuthState,
  DisconnectReason,
  makeCacheableSignalKeyStore,
  fetchLatestBaileysVersion,
} from '@whiskeysockets/baileys';
import { Boom } from '@hapi/boom';
import P from 'pino';
import qrcode from 'qrcode';
import mqtt from 'mqtt';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const app = express();

// CORS Configuration
const allowedOrigins = process.env.ALLOWED_ORIGINS?.split(',') || ['http://localhost:5173'];
app.use(cors({
  origin: (origin, callback) => {
    if (!origin || allowedOrigins.includes(origin)) {
      callback(null, true);
    } else {
      callback(new Error('Not allowed by CORS'));
    }
  },
  credentials: true
}));
app.use(express.json());

// Global state
let sock = null;
let qrCodeData = null;
let pairingCode = null;
let authMethod = 'pairing'; // 'qr' or 'pairing'
let connectionState = {
  status: 'disconnected', // disconnected, connecting, syncing, connected
  phone: null,
  syncProgress: 0,
  lastActivity: null,
  authMethod: 'pairing',
  qrCode: null,
};
let recipients = [];
let mqttClient = null;

// Logger
const logger = P({ level: process.env.LOG_LEVEL || 'silent' });

// MQTT Configuration
const MQTT_CONFIG = {
  host: process.env.MQTT_HOST,
  port: parseInt(process.env.MQTT_PORT || '1883'),
  username: process.env.MQTT_USER,
  password: process.env.MQTT_PASSWORD,
  topic_event: process.env.MQTT_TOPIC_EVENT || 'lab/zaks/event',
  topic_alert: process.env.MQTT_TOPIC_ALERT || 'lab/zaks/alert',
};

// Validate required environment variables
if (!MQTT_CONFIG.host || !MQTT_CONFIG.username || !MQTT_CONFIG.password) {
  console.error('❌ ERROR: Missing required MQTT environment variables!');
  console.error('Please create a .env file based on .env.example');
  process.exit(1);
}

// Initialize MQTT
function initMQTT() {
  mqttClient = mqtt.connect(`mqtt://${MQTT_CONFIG.host}:${MQTT_CONFIG.port}`, {
    username: MQTT_CONFIG.username,
    password: MQTT_CONFIG.password,
    clientId: `whatsapp-server-${Date.now()}`,
  });

  mqttClient.on('connect', () => {
    console.log('✅ MQTT Connected');
    mqttClient.subscribe([MQTT_CONFIG.topic_event, MQTT_CONFIG.topic_alert]);
  });

  mqttClient.on('message', async (topic, message) => {
    try {
      const data = JSON.parse(message.toString());
      
      if (topic === MQTT_CONFIG.topic_alert && sock && connectionState.status === 'connected') {
        await handleFireAlert(data);
      }
    } catch (err) {
      console.error('MQTT message error:', err);
    }
  });

  mqttClient.on('error', (err) => {
    console.error('MQTT Error:', err);
  });
}

// Handle Fire Alert
async function handleFireAlert(alertData) {
  if (recipients.length === 0) {
    console.log('⚠️  No recipients configured');
    return;
  }

  const { alert, conf, level, bbox, gemini, ts, temperature, humidity, gas } = alertData;
  
  // Determine risk level
  const riskStatus = level === 'CRITICAL' ? '🔴 BAHAYA!' : level === 'HIGH' ? '🟠 BERESIKO TINGGI' : '🟡 BERESIKO';
  
  // Build message
  let message = `*🔥 DETEKSI KEBAKARAN ${riskStatus}*\n\n`;
  message += `📊 *Data Sensor:*\n`;
  message += `🌡️ Suhu: ${temperature || 'N/A'}°C\n`;
  message += `💧 Kelembapan: ${humidity || 'N/A'}%\n`;
  message += `☁️ Gas: ${gas || 'N/A'} ppm\n\n`;
  message += `🎯 *Deteksi:*\n`;
  message += `• Confidence: ${(conf * 100).toFixed(1)}%\n`;
  message += `• Level: ${level}\n`;
  message += `• ${gemini ? '✅ Verified by AI' : '⏳ Pending verification'}\n\n`;
  message += `⏰ Waktu: ${new Date(ts * 1000).toLocaleString('id-ID')}\n\n`;
  message += `⚠️ *SEGERA CEK RUANGAN!*`;

  // Send to all recipients
  for (const recipient of recipients) {
    try {
      const jid = recipient.includes('@') ? recipient : `${recipient}@s.whatsapp.net`;
      
      // Send message
      await sock.sendMessage(jid, { text: message });
      
      console.log(`✅ Fire alert sent to ${recipient}`);
    } catch (err) {
      console.error(`❌ Failed to send to ${recipient}:`, err);
    }
  }
}

// Send Safe Status
async function sendSafeStatus(recipient) {
  const message = `*✅ STATUS AMAN*\n\n`;
  message += `Sistem fire detection aktif dan tidak mendeteksi ancaman.\n`;
  message += `Semua sensor dalam kondisi normal.\n\n`;
  message += `⏰ ${new Date().toLocaleString('id-ID')}`;

  try {
    const jid = recipient.includes('@') ? recipient : `${recipient}@s.whatsapp.net`;
    await sock.sendMessage(jid, { text: message });
    return true;
  } catch (err) {
    console.error('Failed to send safe status:', err);
    return false;
  }
}

// Connect to WhatsApp (supports both QR and Pairing)
async function connectToWhatsApp(phoneNumber = null, method = 'pairing') {
  try {
    connectionState.status = 'connecting';
    connectionState.authMethod = method;
    authMethod = method;
    
    // Multi-file auth state
    const authDir = path.join(__dirname, 'auth_info');
    if (!fs.existsSync(authDir)) {
      fs.mkdirSync(authDir, { recursive: true });
    }
    
    const { state, saveCreds } = await useMultiFileAuthState(authDir);
    const { version } = await fetchLatestBaileysVersion();

    sock = makeWASocket({
      version,
      auth: {
        creds: state.creds,
        keys: makeCacheableSignalKeyStore(state.keys, logger),
      },
      logger,
      printQRInTerminal: method === 'qr', // Print QR in terminal for QR method
      browser: [
        process.env.WA_BROWSER_NAME || 'Fire Detection System',
        process.env.WA_BROWSER_TYPE || 'Chrome',
        process.env.WA_BROWSER_VERSION || '110.0.0'
      ],
      defaultQueryTimeoutMs: undefined,
    });

    // Handle authentication based on method
    if (!sock.authState.creds.registered) {
      if (method === 'pairing' && phoneNumber) {
        // Pairing Code Method
        const cleanPhone = phoneNumber.replace(/[^0-9]/g, '');
        connectionState.phone = cleanPhone;
        
        console.log(`📱 Requesting pairing code for ${cleanPhone}...`);
        
        setTimeout(async () => {
          try {
            pairingCode = await sock.requestPairingCode(cleanPhone);
            console.log(`🔑 Pairing Code: ${pairingCode}`);
            connectionState.pairingCode = pairingCode;
          } catch (err) {
            console.error('❌ Failed to request pairing code:', err);
            connectionState.status = 'error';
          }
        }, 3000);
      } else if (method === 'qr') {
        // QR Code Method - QR will be generated in connection.update event
        console.log('📱 Waiting for QR code...');
      }
    }

    // Save credentials on update
    sock.ev.on('creds.update', saveCreds);

    // Handle connection updates
    sock.ev.on('connection.update', async (update) => {
      const { connection, lastDisconnect, qr } = update;

      if (qr) {
        // Generate QR Code as Data URL
        qrCodeData = await qrcode.toDataURL(qr);
        connectionState.qrCode = qrCodeData;
        console.log('📱 QR Code generated!');
      }

      if (connection === 'close') {
        const shouldReconnect =
          (lastDisconnect?.error instanceof Boom &&
            lastDisconnect.error.output?.statusCode !== DisconnectReason.loggedOut);

        console.log('Connection closed:', lastDisconnect?.error, 'Reconnecting:', shouldReconnect);

        if (shouldReconnect) {
          setTimeout(() => connectToWhatsApp(phoneNumber), 5000);
        } else {
          connectionState.status = 'disconnected';
          pairingCode = null;
          qrCodeData = null;
        }
      } else if (connection === 'connecting') {
        connectionState.status = 'connecting';
      } else if (connection === 'open') {
        console.log('✅ WhatsApp Connected!');
        connectionState.status = 'connected';
        connectionState.lastActivity = Date.now();
        
        // Clear auth data
        pairingCode = null;
        qrCodeData = null;
        connectionState.pairingCode = null;
        connectionState.qrCode = null;
      }
    });

    // Handle message sync
    sock.ev.on('messaging-history.set', ({ messages, chats, contacts, isLatest }) => {
      console.log(`📥 Syncing... Messages: ${messages.length}, Chats: ${chats.length}`);
      connectionState.status = 'syncing';
      connectionState.syncProgress = isLatest ? 100 : 50;
    });

    // Handle messages
    sock.ev.on('messages.upsert', async ({ messages, type }) => {
      if (type === 'notify') {
        for (const msg of messages) {
          if (!msg.key.fromMe && msg.message) {
            console.log('📨 Message received:', msg.key.remoteJid);
          }
        }
      }
    });

    return { success: true };
  } catch (err) {
    console.error('❌ Connection error:', err);
    connectionState.status = 'error';
    return { success: false, error: err.message };
  }
}

// Disconnect WhatsApp
async function disconnectWhatsApp() {
  if (sock) {
    try {
      await sock.logout();
      sock = null;
      connectionState.status = 'disconnected';
      connectionState.phone = null;
      pairingCode = null;
      qrCodeData = null;
      console.log('✅ WhatsApp Disconnected');
      return { success: true };
    } catch (err) {
      console.error('❌ Disconnect error:', err);
      return { success: false, error: err.message };
    }
  }
  return { success: true };
}

// Delete session
function deleteSession() {
  const authDir = path.join(__dirname, 'auth_info');
  if (fs.existsSync(authDir)) {
    fs.rmSync(authDir, { recursive: true, force: true });
    console.log('🗑️ Session deleted');
  }
  sock = null;
  connectionState = {
    status: 'disconnected',
    phone: null,
    syncProgress: 0,
    lastActivity: null,
    authMethod: 'pairing',
    pairingCode: null,
    qrCode: null,
  };
  authMethod = 'pairing';
  pairingCode = null;
  qrCodeData = null;
}

// ==================== API ROUTES ====================

// Get connection status
app.get('/api/whatsapp/status', (req, res) => {
  res.json({
    ...connectionState,
    pairingCode: pairingCode,
    qrCode: qrCodeData,
    hasSession: fs.existsSync(path.join(__dirname, 'auth_info')),
  });
});

// Start WhatsApp connection
app.post('/api/whatsapp/start', async (req, res) => {
  const { phoneNumber, method = 'pairing' } = req.body;

  // Validate based on method
  if (method === 'pairing' && !phoneNumber) {
    return res.status(400).json({ error: 'Phone number required for pairing code method' });
  }

  const result = await connectToWhatsApp(phoneNumber, method);
  res.json(result);
});

// Stop WhatsApp connection
app.post('/api/whatsapp/stop', async (req, res) => {
  const result = await disconnectWhatsApp();
  res.json(result);
});

// Delete session
app.post('/api/whatsapp/delete-session', (req, res) => {
  deleteSession();
  res.json({ success: true });
});

// Get recipients
app.get('/api/whatsapp/recipients', (req, res) => {
  res.json({ recipients });
});

// Add recipient
app.post('/api/whatsapp/recipients', (req, res) => {
  const { phoneNumber, name } = req.body;

  if (!phoneNumber) {
    return res.status(400).json({ error: 'Phone number required' });
  }

  const recipient = {
    id: Date.now().toString(),
    phoneNumber: phoneNumber.replace(/[^0-9]/g, ''),
    name: name || phoneNumber,
    addedAt: Date.now(),
  };

  recipients.push(recipient);
  res.json({ success: true, recipient });
});

// Remove recipient
app.delete('/api/whatsapp/recipients/:id', (req, res) => {
  const { id } = req.params;
  recipients = recipients.filter((r) => r.id !== id);
  res.json({ success: true });
});

// Test send message
app.post('/api/whatsapp/test-send', async (req, res) => {
  const { recipient } = req.body;

  if (!sock || connectionState.status !== 'connected') {
    return res.status(400).json({ error: 'WhatsApp not connected' });
  }

  const success = await sendSafeStatus(recipient);
  res.json({ success });
});

// ==================== START SERVER ====================

const PORT = process.env.WA_PORT || 3001;

app.listen(PORT, () => {
  console.log(`\n${'='.repeat(60)}`);
  console.log(`🚀 WhatsApp Baileys Server`);
  console.log(`📡 Running on http://localhost:${PORT}`);
  console.log(`${'='.repeat(60)}\n`);
  
  // Initialize MQTT
  initMQTT();
});

// Graceful shutdown
process.on('SIGINT', async () => {
  console.log('\n⚠️  Shutting down...');
  await disconnectWhatsApp();
  if (mqttClient) mqttClient.end();
  process.exit(0);
});
