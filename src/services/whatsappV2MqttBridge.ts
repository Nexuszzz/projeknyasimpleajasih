/**
 * WhatsApp V2 MQTT Bridge Service
 * Bridges MQTT messages from IoT sensors to WhatsApp V2 API
 * 
 * Flow: MQTT Fire Alert → Parse Data → Send to WhatsApp Recipients
 */

import { MessageService, Utils } from './whatsappV2Service';

// ==================== TYPES ====================

export interface MqttFireAlert {
  alert: string;
  conf: number;
  level: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  bbox: {
    x1: number;
    y1: number;
    x2: number;
    y2: number;
    width: number;
    height: number;
  };
  gemini?: boolean;
  geminiScore?: number;
  geminiReason?: string;
  ts: number;
  temperature?: number;
  humidity?: number;
  gas?: number;
}

export interface MqttFirePhoto {
  detection: {
    id: string;
    timestamp: number;
    confidence: number;
    yoloModel: string;
    cameraId: string;
    cameraIp: string;
    bbox: {
      x1: number;
      y1: number;
      x2: number;
      y2: number;
      width: number;
      height: number;
    };
    geminiVerified?: boolean;
    geminiScore?: number;
    geminiReason?: string;
  };
  snapshot: {
    filename: string;
    url: string;
    fullPath: string;
    timestamp: number;
  };
}

export interface MqttSensorData {
  id: string;
  t: number; // temperature
  h: number; // humidity
  gasA: number; // gas ADC
  gasMv: number; // gas millivolts
  gasD: boolean; // gas digital
  flame: boolean;
  alarm: boolean;
  forceAlarm?: boolean;
}

export interface MqttEvent {
  event: string;
  data?: any;
  timestamp?: number;
}

export interface BridgeConfig {
  device: string; // WhatsApp device number
  recipients: string[]; // Array of recipient phone numbers
  enabled: boolean;
  cooldownMs: number; // Cooldown between alerts
  sendImages: boolean; // Send fire detection images
  sendLocation: boolean; // Send sensor location
  location?: {
    latitude: number;
    longitude: number;
    address: string;
  };
}

// ==================== MQTT BRIDGE CLASS ====================

class WhatsAppV2MqttBridge {
  private config: BridgeConfig;
  private lastAlertTime: number = 0;
  private lastPhotoTime: number = 0;
  private messageQueue: Array<() => Promise<void>> = [];
  private isProcessingQueue: boolean = false;

  constructor(config: BridgeConfig) {
    this.config = config;
  }

  // ==================== CONFIGURATION ====================

  updateConfig(config: Partial<BridgeConfig>) {
    this.config = { ...this.config, ...config };
  }

  getConfig(): BridgeConfig {
    return { ...this.config };
  }

  isEnabled(): boolean {
    return this.config.enabled && !!this.config.device && this.config.recipients.length > 0;
  }

  // ==================== COOLDOWN CHECK ====================

  private canSendAlert(): boolean {
    const now = Date.now();
    if (now - this.lastAlertTime < this.config.cooldownMs) {
      const remaining = Math.ceil((this.config.cooldownMs - (now - this.lastAlertTime)) / 1000);
      console.log(`⏳ Cooldown active. ${remaining}s remaining.`);
      return false;
    }
    return true;
  }

  private canSendPhoto(): boolean {
    const now = Date.now();
    const photoCooldown = this.config.cooldownMs * 2; // 2x cooldown for photos
    if (now - this.lastPhotoTime < photoCooldown) {
      const remaining = Math.ceil((photoCooldown - (now - this.lastPhotoTime)) / 1000);
      console.log(`⏳ Photo cooldown active. ${remaining}s remaining.`);
      return false;
    }
    return true;
  }

  // ==================== MESSAGE QUEUE ====================

  private async enqueue(task: () => Promise<void>) {
    this.messageQueue.push(task);
    if (!this.isProcessingQueue) {
      await this.processQueue();
    }
  }

  private async processQueue() {
    if (this.messageQueue.length === 0) {
      this.isProcessingQueue = false;
      return;
    }

    this.isProcessingQueue = true;

    while (this.messageQueue.length > 0) {
      const task = this.messageQueue.shift();
      if (task) {
        try {
          await task();
          // Delay between messages to avoid rate limiting
          await new Promise(resolve => setTimeout(resolve, 1000));
        } catch (error) {
          console.error('❌ Queue task failed:', error);
        }
      }
    }

    this.isProcessingQueue = false;
  }

  // ==================== HANDLE FIRE ALERT ====================

  async handleFireAlert(data: MqttFireAlert): Promise<void> {
    if (!this.isEnabled()) {
      console.log('⚠️  Bridge disabled');
      return;
    }

    if (!this.canSendAlert()) {
      return;
    }

    console.log('🔥 Processing fire alert via WhatsApp V2...');

    const message = this.buildFireAlertMessage(data);

    for (const recipient of this.config.recipients) {
      this.enqueue(async () => {
        try {
          const formattedPhone = Utils.formatPhone(recipient);
          
          await MessageService.sendText({
            device: this.config.device,
            phone: formattedPhone,
            message,
          });

          console.log(`✅ Fire alert sent to ${recipient}`);
        } catch (error) {
          console.error(`❌ Failed to send to ${recipient}:`, error);
        }
      });
    }

    this.lastAlertTime = Date.now();
  }

  // ==================== HANDLE FIRE PHOTO ====================

  async handleFirePhoto(data: MqttFirePhoto): Promise<void> {
    if (!this.isEnabled() || !this.config.sendImages) {
      console.log('⚠️  Bridge or images disabled');
      return;
    }

    if (!this.canSendPhoto()) {
      return;
    }

    console.log('📸 Processing fire photo via WhatsApp V2...');

    const caption = this.buildFirePhotoCaption(data);
    const imageUrl = `http://localhost:8080${data.snapshot.url}`;

    for (const recipient of this.config.recipients) {
      this.enqueue(async () => {
        try {
          const formattedPhone = Utils.formatPhone(recipient);
          
          // Convert image URL to base64
          const imageBase64 = await Utils.urlToBase64(imageUrl);

          await MessageService.sendImage({
            device: this.config.device,
            phone: formattedPhone,
            image: imageBase64,
            caption,
          });

          console.log(`✅ Fire photo sent to ${recipient}`);
        } catch (error) {
          console.error(`❌ Failed to send photo to ${recipient}:`, error);
          
          // Fallback: send text only
          try {
            await MessageService.sendText({
              device: this.config.device,
              phone: Utils.formatPhone(recipient),
              message: caption + '\n\n⚠️ _Foto tidak dapat dikirim_',
            });
            console.log(`✅ Fallback text sent to ${recipient}`);
          } catch (fallbackError) {
            console.error(`❌ Fallback also failed:`, fallbackError);
          }
        }
      });
    }

    // Send location if enabled
    if (this.config.sendLocation && this.config.location) {
      for (const recipient of this.config.recipients) {
        this.enqueue(async () => {
          try {
            await MessageService.sendLocation({
              device: this.config.device,
              phone: Utils.formatPhone(recipient),
              latitude: this.config.location!.latitude,
              longitude: this.config.location!.longitude,
              address: this.config.location!.address,
            });
            console.log(`✅ Location sent to ${recipient}`);
          } catch (error) {
            console.error(`❌ Failed to send location to ${recipient}:`, error);
          }
        });
      }
    }

    this.lastPhotoTime = Date.now();
  }

  // ==================== HANDLE SENSOR DATA ====================

  async handleSensorData(data: MqttSensorData): Promise<void> {
    if (!this.isEnabled()) {
      return;
    }

    // Only send if there's an alarm condition
    if (!data.alarm && !data.forceAlarm && !data.flame && !data.gasD) {
      return;
    }

    if (!this.canSendAlert()) {
      return;
    }

    console.log('📊 Processing sensor alert via WhatsApp V2...');

    const message = this.buildSensorAlertMessage(data);

    for (const recipient of this.config.recipients) {
      this.enqueue(async () => {
        try {
          await MessageService.sendText({
            device: this.config.device,
            phone: Utils.formatPhone(recipient),
            message,
          });

          console.log(`✅ Sensor alert sent to ${recipient}`);
        } catch (error) {
          console.error(`❌ Failed to send sensor alert to ${recipient}:`, error);
        }
      });
    }

    this.lastAlertTime = Date.now();
  }

  // ==================== HANDLE EVENTS ====================

  async handleEvent(data: MqttEvent): Promise<void> {
    if (!this.isEnabled()) {
      return;
    }

    // Only send critical events
    const criticalEvents = ['flame_on', 'gas_alert', 'alarm_triggered', 'emergency'];
    if (!criticalEvents.includes(data.event)) {
      return;
    }

    if (!this.canSendAlert()) {
      return;
    }

    console.log(`📢 Processing event "${data.event}" via WhatsApp V2...`);

    const message = this.buildEventMessage(data);

    for (const recipient of this.config.recipients) {
      this.enqueue(async () => {
        try {
          await MessageService.sendText({
            device: this.config.device,
            phone: Utils.formatPhone(recipient),
            message,
          });

          console.log(`✅ Event sent to ${recipient}`);
        } catch (error) {
          console.error(`❌ Failed to send event to ${recipient}:`, error);
        }
      });
    }

    this.lastAlertTime = Date.now();
  }

  // ==================== MESSAGE BUILDERS ====================

  private buildFireAlertMessage(data: MqttFireAlert): string {
    const confidencePercent = (data.conf * 100).toFixed(1);
    const riskEmoji = data.level === 'CRITICAL' ? '🔴' : data.level === 'HIGH' ? '🟠' : '🟡';

    let message = `*🔥 DETEKSI KEBAKARAN ${riskEmoji}*\n\n`;
    message += `⚠️ *Level: ${data.level}*\n`;
    message += `🎯 Confidence: *${confidencePercent}%*\n\n`;

    if (data.temperature !== undefined) {
      message += `📊 *Data Sensor:*\n`;
      message += `🌡️ Suhu: ${data.temperature}°C\n`;
      message += `💧 Kelembapan: ${data.humidity}%\n`;
      message += `☁️ Gas: ${data.gas} ppm\n\n`;
    }

    if (data.gemini) {
      const geminiPercent = data.geminiScore ? (data.geminiScore * 100).toFixed(1) : 'N/A';
      message += `🤖 *AI Verification:*\n`;
      message += `✅ Gemini: ${geminiPercent}%\n`;
      if (data.geminiReason) {
        message += `💭 ${data.geminiReason}\n\n`;
      }
    }

    message += `⏰ ${new Date(data.ts * 1000).toLocaleString('id-ID')}\n\n`;
    message += `*⚠️ SEGERA CEK LOKASI SENSOR!*`;

    return message;
  }

  private buildFirePhotoCaption(data: MqttFirePhoto): string {
    const { detection } = data;
    const confidencePercent = (detection.confidence * 100).toFixed(1);

    let caption = `*🔥 DETEKSI API DENGAN BUKTI FOTO!*\n\n`;
    caption += `⚠️ *PERINGATAN: API TERDETEKSI*\n\n`;
    
    caption += `📊 *Tingkat Keyakinan:*\n`;
    caption += `🎯 Detection: *${confidencePercent}%*\n`;
    
    if (detection.geminiVerified && detection.geminiScore) {
      const geminiPercent = (detection.geminiScore * 100).toFixed(1);
      caption += `🤖 AI Verified: *${geminiPercent}%* ✅\n`;
      if (detection.geminiReason) {
        caption += `💭 _${detection.geminiReason}_\n`;
      }
    }
    
    caption += `\n📷 *Sumber:*\n`;
    caption += `📍 Camera: ${detection.cameraId}\n`;
    caption += `🌐 IP: ${detection.cameraIp}\n`;
    caption += `🤖 Model: ${detection.yoloModel}\n\n`;

    caption += `⏰ *Waktu:*\n`;
    caption += `${new Date(detection.timestamp).toLocaleString('id-ID')}\n\n`;

    caption += `*⚠️ TINDAKAN:*\n`;
    caption += `1️⃣ Periksa lokasi SEGERA\n`;
    caption += `2️⃣ Pastikan tidak ada asap/api\n`;
    caption += `3️⃣ Hubungi petugas jika perlu\n`;
    caption += `4️⃣ Evakuasi jika berbahaya\n\n`;
    
    caption += `🆔 ID: \`${detection.id}\``;

    return caption;
  }

  private buildSensorAlertMessage(data: MqttSensorData): string {
    let alertType = '';
    let alertEmoji = '';

    if (data.flame) {
      alertType = 'API TERDETEKSI';
      alertEmoji = '🔥';
    } else if (data.gasD || data.alarm) {
      alertType = 'GAS BERBAHAYA';
      alertEmoji = '☁️';
    } else if (data.forceAlarm) {
      alertType = 'ALARM MANUAL';
      alertEmoji = '🚨';
    }

    let message = `*${alertEmoji} ${alertType} - PERINGATAN!*\n\n`;
    message += `⚠️ *KONDISI BERBAHAYA TERDETEKSI*\n\n`;
    message += `📊 *Data Sensor:*\n`;
    message += `🌡️ Suhu: *${data.t}°C*\n`;
    message += `💧 Kelembapan: *${data.h}%*\n`;
    message += `☁️ Gas ADC: *${data.gasA}* (${data.gasMv}mV)\n`;
    message += `🔥 Flame: *${data.flame ? 'TERDETEKSI ⚠️' : 'Normal ✓'}*\n`;
    message += `💨 Gas Digital: *${data.gasD ? 'BAHAYA ⚠️' : 'Aman ✓'}*\n\n`;
    message += `🆔 Device: \`${data.id}\`\n`;
    message += `⏰ ${new Date().toLocaleString('id-ID')}\n\n`;
    message += `*⚠️ HARAP SEGERA PERIKSA LOKASI!*`;

    return message;
  }

  private buildEventMessage(data: MqttEvent): string {
    let message = `*🚨 EVENT KRITIS*\n\n`;
    message += `📢 *Event:* ${data.event}\n`;
    
    if (data.data) {
      message += `\n📊 *Data:*\n`;
      message += `${JSON.stringify(data.data, null, 2)}\n`;
    }
    
    message += `\n⏰ ${new Date(data.timestamp || Date.now()).toLocaleString('id-ID')}`;
    message += `\n\n*⚠️ SEGERA CEK RUANGAN!*`;

    return message;
  }

  // ==================== TEST FUNCTIONS ====================

  async sendTestMessage(recipient: string): Promise<void> {
    try {
      const message = `*✅ TEST MESSAGE*\n\nWhatsApp V2 Integration is working!\n\n⏰ ${new Date().toLocaleString('id-ID')}`;
      
      await MessageService.sendText({
        device: this.config.device,
        phone: Utils.formatPhone(recipient),
        message,
      });

      console.log(`✅ Test message sent to ${recipient}`);
    } catch (error) {
      console.error('❌ Test message failed:', error);
      throw error;
    }
  }

  async sendSafeStatus(recipient: string): Promise<void> {
    try {
      const message = `*✅ STATUS AMAN*\n\nSistem fire detection aktif dan tidak mendeteksi ancaman.\nSemua sensor dalam kondisi normal.\n\n⏰ ${new Date().toLocaleString('id-ID')}`;
      
      await MessageService.sendText({
        device: this.config.device,
        phone: Utils.formatPhone(recipient),
        message,
      });

      console.log(`✅ Safe status sent to ${recipient}`);
    } catch (error) {
      console.error('❌ Safe status failed:', error);
      throw error;
    }
  }
}

// ==================== SINGLETON INSTANCE ====================

let bridgeInstance: WhatsAppV2MqttBridge | null = null;

export function createBridge(config: BridgeConfig): WhatsAppV2MqttBridge {
  bridgeInstance = new WhatsAppV2MqttBridge(config);
  return bridgeInstance;
}

export function getBridge(): WhatsAppV2MqttBridge | null {
  return bridgeInstance;
}

export default WhatsAppV2MqttBridge;
