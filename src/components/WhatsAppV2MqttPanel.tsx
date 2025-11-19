/**
 * WhatsApp V2 MQTT Integration Panel
 * Monitor and configure MQTT to WhatsApp integration
 */

import { useState, useEffect } from 'react';
import {
  Activity,
  CheckCircle2,
  XCircle,
  Settings,
  Power,
  PowerOff,
  Zap,
  Bell,
  Image as ImageIcon,
  MapPin,
} from 'lucide-react';
import { createBridge, getBridge } from '../services/whatsappV2MqttBridge';
import type { BridgeConfig } from '../services/whatsappV2MqttBridge';

interface Props {
  isDark: boolean;
  selectedDevice: string;
  isConnected: boolean;
  mqttConnected: boolean;
}

export default function WhatsAppV2MqttPanel({ isDark, selectedDevice, isConnected, mqttConnected }: Props) {
  const [config, setConfig] = useState<BridgeConfig>({
    device: selectedDevice,
    recipients: [],
    enabled: false,
    cooldownMs: 60000,
    sendImages: true,
    sendLocation: false,
    location: {
      latitude: -6.2088,
      longitude: 106.8456,
      address: 'Fire Detection Location',
    },
  });

  const [stats] = useState({
    alertsSent: 0,
    photosSent: 0,
    lastAlert: null as number | null,
  });

  // Initialize bridge
  useEffect(() => {
    if (selectedDevice && !getBridge()) {
      createBridge(config);
    }
  }, [selectedDevice]);

  // Update bridge config when device changes
  useEffect(() => {
    const bridge = getBridge();
    if (bridge && selectedDevice) {
      bridge.updateConfig({ ...config, device: selectedDevice });
    }
    setConfig(prev => ({ ...prev, device: selectedDevice }));
  }, [selectedDevice]);

  // Load config from localStorage
  useEffect(() => {
    const saved = localStorage.getItem('whatsappv2_mqtt_config');
    if (saved) {
      try {
        const loadedConfig = JSON.parse(saved);
        setConfig(prev => ({ ...prev, ...loadedConfig }));
      } catch (e) {
        console.error('Failed to load config:', e);
      }
    }
  }, []);

  // Save config to localStorage
  useEffect(() => {
    localStorage.setItem('whatsappv2_mqtt_config', JSON.stringify(config));
    
    const bridge = getBridge();
    if (bridge) {
      bridge.updateConfig(config);
    }
  }, [config]);

  // Load recipients from WhatsAppV2MessageCenter
  useEffect(() => {
    const saved = localStorage.getItem('whatsappv2_recipients');
    if (saved) {
      try {
        const recipients = JSON.parse(saved);
        const phones = recipients.map((r: any) => r.phoneNumber);
        setConfig(prev => ({ ...prev, recipients: phones }));
      } catch (e) {
        console.error('Failed to load recipients:', e);
      }
    }
  }, []);

  function toggleBridge() {
    if (!isConnected) {
      alert('Device belum terkoneksi!');
      return;
    }

    if (!mqttConnected) {
      alert('MQTT belum terkoneksi!');
      return;
    }

    if (config.recipients.length === 0) {
      alert('Tambahkan minimal 1 penerima di Message Center!');
      return;
    }

    setConfig(prev => ({ ...prev, enabled: !prev.enabled }));
  }

  const bridge = getBridge();
  const bridgeEnabled = bridge?.isEnabled() || false;

  return (
    <div className={`backdrop-blur-sm rounded-2xl p-6 shadow-2xl ${
      isDark 
        ? 'bg-gray-800/50 border border-gray-700/50' 
        : 'bg-white border border-gray-200'
    }`}>
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="p-2 bg-green-500/20 rounded-lg">
            <Zap className="w-6 h-6 text-green-400" />
          </div>
          <div>
            <h2 className={`text-xl font-bold ${isDark ? 'text-white' : 'text-gray-900'}`}>
              MQTT Integration
            </h2>
            <p className={`text-sm ${isDark ? 'text-gray-400' : 'text-gray-600'}`}>
              Auto-send fire alerts via WhatsApp
            </p>
          </div>
        </div>

        {/* Enable/Disable Switch */}
        <button
          onClick={toggleBridge}
          disabled={!isConnected || !mqttConnected}
          className={`flex items-center gap-2 px-4 py-2 rounded-xl font-semibold transition-all ${
            config.enabled
              ? 'bg-green-500/20 hover:bg-green-500/30 text-green-400 border border-green-500/30'
              : 'bg-gray-500/20 hover:bg-gray-500/30 text-gray-400 border border-gray-500/30'
          } disabled:opacity-50 disabled:cursor-not-allowed`}
        >
          {config.enabled ? (
            <>
              <Power className="w-5 h-5" />
              Enabled
            </>
          ) : (
            <>
              <PowerOff className="w-5 h-5" />
              Disabled
            </>
          )}
        </button>
      </div>

      <div className="grid md:grid-cols-2 gap-6">
        {/* Left: Status & Stats */}
        <div className="space-y-4">
          <h3 className={`font-semibold text-sm ${isDark ? 'text-gray-300' : 'text-gray-700'}`}>
            📊 Integration Status
          </h3>

          {/* Status Cards */}
          <div className="grid grid-cols-2 gap-3">
            {/* WhatsApp Status */}
            <div className={`p-4 rounded-xl ${
              isConnected
                ? isDark ? 'bg-green-500/10 border border-green-500/30' : 'bg-green-50 border border-green-300'
                : isDark ? 'bg-red-500/10 border border-red-500/30' : 'bg-red-50 border border-red-300'
            }`}>
              <div className="flex items-center gap-2 mb-2">
                {isConnected ? (
                  <CheckCircle2 className="w-5 h-5 text-green-400" />
                ) : (
                  <XCircle className="w-5 h-5 text-red-400" />
                )}
                <span className={`text-sm font-semibold ${
                  isConnected ? 'text-green-400' : 'text-red-400'
                }`}>
                  WhatsApp
                </span>
              </div>
              <p className={`text-xs ${isDark ? 'text-gray-400' : 'text-gray-600'}`}>
                {isConnected ? 'Connected' : 'Disconnected'}
              </p>
            </div>

            {/* MQTT Status */}
            <div className={`p-4 rounded-xl ${
              mqttConnected
                ? isDark ? 'bg-green-500/10 border border-green-500/30' : 'bg-green-50 border border-green-300'
                : isDark ? 'bg-red-500/10 border border-red-500/30' : 'bg-red-50 border border-red-300'
            }`}>
              <div className="flex items-center gap-2 mb-2">
                {mqttConnected ? (
                  <CheckCircle2 className="w-5 h-5 text-green-400" />
                ) : (
                  <XCircle className="w-5 h-5 text-red-400" />
                )}
                <span className={`text-sm font-semibold ${
                  mqttConnected ? 'text-green-400' : 'text-red-400'
                }`}>
                  MQTT
                </span>
              </div>
              <p className={`text-xs ${isDark ? 'text-gray-400' : 'text-gray-600'}`}>
                {mqttConnected ? 'Connected' : 'Disconnected'}
              </p>
            </div>

            {/* Bridge Status */}
            <div className={`p-4 rounded-xl col-span-2 ${
              bridgeEnabled
                ? isDark ? 'bg-blue-500/10 border border-blue-500/30' : 'bg-blue-50 border border-blue-300'
                : isDark ? 'bg-gray-500/10 border border-gray-500/30' : 'bg-gray-50 border border-gray-300'
            }`}>
              <div className="flex items-center gap-2 mb-2">
                <Activity className={`w-5 h-5 ${bridgeEnabled ? 'text-blue-400 animate-pulse' : 'text-gray-400'}`} />
                <span className={`text-sm font-semibold ${
                  bridgeEnabled ? 'text-blue-400' : 'text-gray-400'
                }`}>
                  MQTT → WhatsApp Bridge
                </span>
              </div>
              <p className={`text-xs ${isDark ? 'text-gray-400' : 'text-gray-600'}`}>
                {bridgeEnabled ? `Active • ${config.recipients.length} recipients` : 'Inactive'}
              </p>
            </div>
          </div>

          {/* Stats */}
          <div className={`p-4 rounded-xl ${isDark ? 'bg-gray-900/30' : 'bg-gray-50'}`}>
            <h4 className={`font-semibold text-sm mb-3 ${isDark ? 'text-white' : 'text-gray-900'}`}>
              📈 Statistics (Session)
            </h4>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between">
                <span className={isDark ? 'text-gray-400' : 'text-gray-600'}>
                  <Bell className="w-4 h-4 inline mr-1" />
                  Alerts Sent:
                </span>
                <span className={`font-bold ${isDark ? 'text-white' : 'text-gray-900'}`}>
                  {stats.alertsSent}
                </span>
              </div>
              <div className="flex justify-between">
                <span className={isDark ? 'text-gray-400' : 'text-gray-600'}>
                  <ImageIcon className="w-4 h-4 inline mr-1" />
                  Photos Sent:
                </span>
                <span className={`font-bold ${isDark ? 'text-white' : 'text-gray-900'}`}>
                  {stats.photosSent}
                </span>
              </div>
              <div className="flex justify-between">
                <span className={isDark ? 'text-gray-400' : 'text-gray-600'}>
                  Last Alert:
                </span>
                <span className={`font-medium ${isDark ? 'text-white' : 'text-gray-900'}`}>
                  {stats.lastAlert ? new Date(stats.lastAlert).toLocaleTimeString('id-ID') : '-'}
                </span>
              </div>
            </div>
          </div>
        </div>

        {/* Right: Configuration */}
        <div className="space-y-4">
          <div className="flex items-center gap-2">
            <Settings className={`w-5 h-5 ${isDark ? 'text-gray-400' : 'text-gray-600'}`} />
            <h3 className={`font-semibold text-sm ${isDark ? 'text-gray-300' : 'text-gray-700'}`}>
              ⚙️ Configuration
            </h3>
          </div>

          <div className="space-y-4">
            {/* Cooldown */}
            <div>
              <label className={`block text-sm font-medium mb-2 ${isDark ? 'text-gray-300' : 'text-gray-700'}`}>
                Alert Cooldown (seconds)
              </label>
              <input
                type="number"
                value={config.cooldownMs / 1000}
                onChange={(e) => setConfig(prev => ({
                  ...prev,
                  cooldownMs: parseInt(e.target.value) * 1000
                }))}
                min="10"
                max="300"
                className={`w-full px-4 py-2 rounded-lg focus:outline-none focus:ring-2 focus:ring-green-500 ${
                  isDark 
                    ? 'bg-gray-900/50 border border-gray-600/50 text-white'
                    : 'bg-white border border-gray-300 text-gray-900'
                }`}
              />
              <p className={`mt-1 text-xs ${isDark ? 'text-gray-400' : 'text-gray-600'}`}>
                Minimum time between alerts to prevent spam
              </p>
            </div>

            {/* Send Images Toggle */}
            <div className="flex items-center justify-between">
              <div>
                <label className={`block text-sm font-medium ${isDark ? 'text-gray-300' : 'text-gray-700'}`}>
                  Send Fire Detection Images
                </label>
                <p className={`text-xs ${isDark ? 'text-gray-400' : 'text-gray-600'}`}>
                  Include fire photo with alerts
                </p>
              </div>
              <button
                onClick={() => setConfig(prev => ({ ...prev, sendImages: !prev.sendImages }))}
                className={`relative w-12 h-6 rounded-full transition-all ${
                  config.sendImages
                    ? 'bg-green-500'
                    : isDark ? 'bg-gray-600' : 'bg-gray-300'
                }`}
              >
                <div className={`absolute top-0.5 left-0.5 w-5 h-5 bg-white rounded-full transition-transform ${
                  config.sendImages ? 'translate-x-6' : ''
                }`} />
              </button>
            </div>

            {/* Send Location Toggle */}
            <div className="flex items-center justify-between">
              <div>
                <label className={`block text-sm font-medium ${isDark ? 'text-gray-300' : 'text-gray-700'}`}>
                  Send Sensor Location
                </label>
                <p className={`text-xs ${isDark ? 'text-gray-400' : 'text-gray-600'}`}>
                  Include GPS coordinates with alerts
                </p>
              </div>
              <button
                onClick={() => setConfig(prev => ({ ...prev, sendLocation: !prev.sendLocation }))}
                className={`relative w-12 h-6 rounded-full transition-all ${
                  config.sendLocation
                    ? 'bg-green-500'
                    : isDark ? 'bg-gray-600' : 'bg-gray-300'
                }`}
              >
                <div className={`absolute top-0.5 left-0.5 w-5 h-5 bg-white rounded-full transition-transform ${
                  config.sendLocation ? 'translate-x-6' : ''
                }`} />
              </button>
            </div>

            {/* Location Configuration (if enabled) */}
            {config.sendLocation && (
              <div className={`p-4 rounded-xl space-y-3 ${isDark ? 'bg-gray-900/30' : 'bg-gray-50'}`}>
                <div className="flex items-center gap-2 mb-2">
                  <MapPin className={`w-4 h-4 ${isDark ? 'text-green-400' : 'text-green-600'}`} />
                  <span className={`text-sm font-semibold ${isDark ? 'text-white' : 'text-gray-900'}`}>
                    Location Settings
                  </span>
                </div>

                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className={`block text-xs font-medium mb-1 ${isDark ? 'text-gray-400' : 'text-gray-600'}`}>
                      Latitude
                    </label>
                    <input
                      type="text"
                      value={config.location?.latitude || ''}
                      onChange={(e) => setConfig(prev => ({
                        ...prev,
                        location: {
                          ...prev.location!,
                          latitude: parseFloat(e.target.value) || 0
                        }
                      }))}
                      placeholder="-6.2088"
                      className={`w-full px-3 py-2 text-sm rounded-lg focus:outline-none focus:ring-2 focus:ring-green-500 ${
                        isDark 
                          ? 'bg-gray-800/50 border border-gray-600/50 text-white'
                          : 'bg-white border border-gray-300 text-gray-900'
                      }`}
                    />
                  </div>

                  <div>
                    <label className={`block text-xs font-medium mb-1 ${isDark ? 'text-gray-400' : 'text-gray-600'}`}>
                      Longitude
                    </label>
                    <input
                      type="text"
                      value={config.location?.longitude || ''}
                      onChange={(e) => setConfig(prev => ({
                        ...prev,
                        location: {
                          ...prev.location!,
                          longitude: parseFloat(e.target.value) || 0
                        }
                      }))}
                      placeholder="106.8456"
                      className={`w-full px-3 py-2 text-sm rounded-lg focus:outline-none focus:ring-2 focus:ring-green-500 ${
                        isDark 
                          ? 'bg-gray-800/50 border border-gray-600/50 text-white'
                          : 'bg-white border border-gray-300 text-gray-900'
                      }`}
                    />
                  </div>
                </div>

                <div>
                  <label className={`block text-xs font-medium mb-1 ${isDark ? 'text-gray-400' : 'text-gray-600'}`}>
                    Address
                  </label>
                  <input
                    type="text"
                    value={config.location?.address || ''}
                    onChange={(e) => setConfig(prev => ({
                      ...prev,
                      location: {
                        ...prev.location!,
                        address: e.target.value
                      }
                    }))}
                    placeholder="Fire Detection Location"
                    className={`w-full px-3 py-2 text-sm rounded-lg focus:outline-none focus:ring-2 focus:ring-green-500 ${
                      isDark 
                        ? 'bg-gray-800/50 border border-gray-600/50 text-white'
                        : 'bg-white border border-gray-300 text-gray-900'
                    }`}
                  />
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
