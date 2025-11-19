/**
 * WhatsApp V2 Service - REST API Integration
 * Powered by: go-whatsapp-web-multidevice (aldinokemal)
 * 
 * This service handles all interactions with the Go-based WhatsApp API server
 */

const API_BASE = import.meta.env.VITE_WHATSAPP_V2_API_URL || 'http://localhost:3000';
const API_KEY = import.meta.env.VITE_WHATSAPP_V2_API_KEY || '';

// ==================== TYPES ====================

export interface Device {
  device: string;
  name: string;
  is_connected: boolean;
  jid: string;
  platform?: string;
}

export interface UserInfo {
  phone: string;
  name: string;
  push_name: string;
  platform: string;
}

export interface QRCodeResponse {
  qr_code: string; // base64 data URL
  timeout: number;
}

export interface SendMessageRequest {
  device: string;
  phone: string;
  message: string;
}

export interface SendImageRequest {
  device: string;
  phone: string;
  image: string; // base64 or URL
  caption?: string;
  view_once?: boolean;
}

export interface SendFileRequest {
  device: string;
  phone: string;
  file: string; // base64 or URL
  caption?: string;
  filename?: string;
}

export interface SendLocationRequest {
  device: string;
  phone: string;
  latitude: number;
  longitude: number;
  address?: string;
}

export interface SendContactRequest {
  device: string;
  phone: string;
  contact_name: string;
  contact_phone: string;
}

export interface GroupInfo {
  jid: string;
  name: string;
  owner: string;
  participants: string[];
  created_at: number;
}

export interface CreateGroupRequest {
  device: string;
  name: string;
  participants: string[]; // Array of phone numbers
}

export interface SendGroupMessageRequest {
  device: string;
  group_jid: string;
  message: string;
}

export interface ApiResponse<T = any> {
  code: number;
  message: string;
  data?: T;
  errors?: string[];
}

// ==================== API HELPER ====================

class WhatsAppV2Error extends Error {
  code: number;
  errors?: string[];

  constructor(message: string, code: number, errors?: string[]) {
    super(message);
    this.name = 'WhatsAppV2Error';
    this.code = code;
    this.errors = errors;
  }
}

async function apiRequest<T = any>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const headers: HeadersInit = {
    'Content-Type': 'application/json',
    ...(API_KEY && { 'Authorization': `Bearer ${API_KEY}` }),
    ...options.headers,
  };

  try {
    const response = await fetch(`${API_BASE}${endpoint}`, {
      ...options,
      headers,
    });

    const data: ApiResponse<T> = await response.json();

    if (!response.ok || data.code !== 200) {
      throw new WhatsAppV2Error(
        data.message || 'API request failed',
        data.code || response.status,
        data.errors
      );
    }

    return data.data as T;
  } catch (error) {
    if (error instanceof WhatsAppV2Error) {
      throw error;
    }

    // Network or parsing error
    throw new WhatsAppV2Error(
      error instanceof Error ? error.message : 'Unknown error occurred',
      500
    );
  }
}

// ==================== APP MANAGEMENT ====================

export const AppService = {
  /**
   * Get all connected devices
   */
  async getDevices(): Promise<{ devices: Device[] }> {
    return apiRequest('/app/devices');
  },

  /**
   * Generate QR code for login
   * @param device - Phone number (e.g., "628xxx")
   */
  async login(device: string): Promise<QRCodeResponse> {
    return apiRequest(`/app/login?device=${encodeURIComponent(device)}`);
  },

  /**
   * Logout from WhatsApp
   * @param device - Phone number
   */
  async logout(device: string): Promise<{ message: string }> {
    return apiRequest(`/app/logout?device=${encodeURIComponent(device)}`);
  },

  /**
   * Reconnect to WhatsApp if disconnected
   * @param device - Phone number
   */
  async reconnect(device: string): Promise<{ message: string }> {
    return apiRequest(`/app/reconnect?device=${encodeURIComponent(device)}`);
  },
};

// ==================== USER MANAGEMENT ====================

export const UserService = {
  /**
   * Get user info
   * @param device - Phone number
   */
  async getInfo(device: string): Promise<UserInfo> {
    return apiRequest(`/user/info?device=${encodeURIComponent(device)}`);
  },

  /**
   * Get user's privacy settings
   * @param device - Phone number
   */
  async getPrivacy(device: string): Promise<any> {
    return apiRequest(`/user/my/privacy?device=${encodeURIComponent(device)}`);
  },

  /**
   * Get user's groups
   * @param device - Phone number
   */
  async getGroups(device: string): Promise<{ groups: GroupInfo[] }> {
    return apiRequest(`/user/my/groups?device=${encodeURIComponent(device)}`);
  },
};

// ==================== MESSAGING ====================

export const MessageService = {
  /**
   * Send text message
   */
  async sendText(request: SendMessageRequest): Promise<{ message_id: string }> {
    return apiRequest('/send/message', {
      method: 'POST',
      body: JSON.stringify(request),
    });
  },

  /**
   * Send image with optional caption
   */
  async sendImage(request: SendImageRequest): Promise<{ message_id: string }> {
    return apiRequest('/send/image', {
      method: 'POST',
      body: JSON.stringify(request),
    });
  },

  /**
   * Send file (PDF, DOC, etc)
   */
  async sendFile(request: SendFileRequest): Promise<{ message_id: string }> {
    return apiRequest('/send/file', {
      method: 'POST',
      body: JSON.stringify(request),
    });
  },

  /**
   * Send video with optional caption
   */
  async sendVideo(request: SendImageRequest): Promise<{ message_id: string }> {
    return apiRequest('/send/video', {
      method: 'POST',
      body: JSON.stringify(request),
    });
  },

  /**
   * Send contact card
   */
  async sendContact(request: SendContactRequest): Promise<{ message_id: string }> {
    return apiRequest('/send/contact', {
      method: 'POST',
      body: JSON.stringify(request),
    });
  },

  /**
   * Send location
   */
  async sendLocation(request: SendLocationRequest): Promise<{ message_id: string }> {
    return apiRequest('/send/location', {
      method: 'POST',
      body: JSON.stringify(request),
    });
  },
};

// ==================== GROUP MANAGEMENT ====================

export const GroupService = {
  /**
   * Create new group
   */
  async create(request: CreateGroupRequest): Promise<{ group_jid: string }> {
    return apiRequest('/group/create', {
      method: 'POST',
      body: JSON.stringify(request),
    });
  },

  /**
   * Send message to group
   */
  async sendMessage(request: SendGroupMessageRequest): Promise<{ message_id: string }> {
    return apiRequest('/group/send/message', {
      method: 'POST',
      body: JSON.stringify(request),
    });
  },

  /**
   * Leave group
   */
  async leave(device: string, groupJid: string): Promise<{ message: string }> {
    return apiRequest('/group/leave', {
      method: 'POST',
      body: JSON.stringify({ device, group_jid: groupJid }),
    });
  },
};

// ==================== UTILITY FUNCTIONS ====================

export const Utils = {
  /**
   * Format phone number to WhatsApp format
   * Converts: 08123456789 -> 628123456789
   */
  formatPhone(phone: string): string {
    let cleaned = phone.replace(/\D/g, '');
    
    // Replace leading 0 with 62 (Indonesia)
    if (cleaned.startsWith('0')) {
      cleaned = '62' + cleaned.substring(1);
    }
    
    // Add 62 if not present
    if (!cleaned.startsWith('62')) {
      cleaned = '62' + cleaned;
    }
    
    return cleaned;
  },

  /**
   * Validate phone number format
   */
  isValidPhone(phone: string): boolean {
    const cleaned = phone.replace(/\D/g, '');
    // Indonesian phone: 62 + 8-13 digits
    return /^62\d{8,13}$/.test(cleaned);
  },

  /**
   * Convert image file to base64
   */
  async fileToBase64(file: File): Promise<string> {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => {
        const result = reader.result as string;
        resolve(result);
      };
      reader.onerror = reject;
      reader.readAsDataURL(file);
    });
  },

  /**
   * Download image from URL and convert to base64
   */
  async urlToBase64(url: string): Promise<string> {
    try {
      const response = await fetch(url);
      const blob = await response.blob();
      return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(reader.result as string);
        reader.onerror = reject;
        reader.readAsDataURL(blob);
      });
    } catch (error) {
      throw new Error('Failed to download and convert image');
    }
  },

  /**
   * Format message with WhatsApp text formatting
   */
  formatMessage(text: string, options?: {
    bold?: string[];
    italic?: string[];
    monospace?: string[];
  }): string {
    let formatted = text;

    if (options?.bold) {
      options.bold.forEach(word => {
        formatted = formatted.replace(new RegExp(word, 'g'), `*${word}*`);
      });
    }

    if (options?.italic) {
      options.italic.forEach(word => {
        formatted = formatted.replace(new RegExp(word, 'g'), `_${word}_`);
      });
    }

    if (options?.monospace) {
      options.monospace.forEach(word => {
        formatted = formatted.replace(new RegExp(word, 'g'), `\`\`\`${word}\`\`\``);
      });
    }

    return formatted;
  },
};

// ==================== EXPORT DEFAULT ====================

export default {
  App: AppService,
  User: UserService,
  Message: MessageService,
  Group: GroupService,
  Utils,
  WhatsAppV2Error,
};
