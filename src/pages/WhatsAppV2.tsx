/**
 * WhatsApp V2 Integration Page
 * Complete integration with go-whatsapp-web-multidevice API
 */

import { useState, useEffect } from 'react';
import { useTelemetryStore } from '../store/useTelemetryStore';
import WhatsAppV2Manager from '../components/WhatsAppV2Manager';
import WhatsAppV2MessageCenter from '../components/WhatsAppV2MessageCenter';
import WhatsAppV2MqttPanel from '../components/WhatsAppV2MqttPanel';
import { AppService } from '../services/whatsappV2Service';
import { Smartphone, Zap } from 'lucide-react';

export default function WhatsAppV2() {
  const { preferences, connectionStatus } = useTelemetryStore();
  const isDark = preferences.theme === 'dark';
  
  const [selectedDevice, setSelectedDevice] = useState<string>('');
  const [isConnected, setIsConnected] = useState(false);

  // Monitor device status
  useEffect(() => {
    const checkDevices = async () => {
      try {
        const result = await AppService.getDevices();
        
        if (result.devices && result.devices.length > 0) {
          // Auto-select first device if none selected
          if (!selectedDevice) {
            setSelectedDevice(result.devices[0].device);
          }
          
          // Update connection status for selected device
          const device = result.devices.find(d => d.device === selectedDevice);
          setIsConnected(device?.is_connected || false);
        }
      } catch (error) {
        console.error('Failed to check devices:', error);
      }
    };

    checkDevices();
    const interval = setInterval(checkDevices, 5000);
    return () => clearInterval(interval);
  }, [selectedDevice]);

  const mqttConnected = connectionStatus === 'connected';

  return (
    <div className={`min-h-screen p-6 transition-colors ${
      isDark 
        ? 'bg-gradient-to-br from-gray-900 via-gray-800 to-gray-900' 
        : 'bg-gradient-to-br from-gray-50 via-white to-gray-100'
    }`}>
      <div className="max-w-7xl mx-auto space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <div className="p-3 bg-gradient-to-br from-green-500/20 to-blue-500/20 rounded-xl border border-green-500/30">
              <Smartphone className="w-8 h-8 text-green-400" />
            </div>
            <div>
              <h1 className={`text-3xl font-bold mb-1 ${isDark ? 'text-white' : 'text-gray-900'}`}>
                WhatsApp V2 Integration
              </h1>
              <p className={isDark ? 'text-gray-400' : 'text-gray-600'}>
                Powered by go-whatsapp-web-multidevice • Multi-Device Support • MQTT Integration
              </p>
            </div>
          </div>

          {/* Status Badge */}
          <div className={`flex items-center gap-3 px-6 py-3 rounded-xl border backdrop-blur-sm ${
            isConnected
              ? 'bg-green-500/10 border-green-500/50'
              : 'bg-gray-500/10 border-gray-500/50'
          }`}>
            <div className={`relative ${isConnected ? '' : 'opacity-50'}`}>
              {isConnected && (
                <div className="absolute inset-0 animate-ping bg-green-400 rounded-full opacity-30"></div>
              )}
              <div className={`relative w-3 h-3 rounded-full ${
                isConnected ? 'bg-green-400' : 'bg-gray-400'
              }`}></div>
            </div>
            <span className={`font-semibold ${
              isConnected ? 'text-green-400' : 'text-gray-400'
            }`}>
              {isConnected ? 'WhatsApp Connected' : 'WhatsApp Disconnected'}
            </span>
          </div>
        </div>

        {/* Device Manager */}
        <WhatsAppV2Manager 
          isDark={isDark}
        />

        {/* Message Center & MQTT Integration */}
        <div className="grid lg:grid-cols-2 gap-6">
          <WhatsAppV2MessageCenter
            isDark={isDark}
            selectedDevice={selectedDevice}
            isConnected={isConnected}
          />

          <div className="space-y-6">
            <WhatsAppV2MqttPanel
              isDark={isDark}
              selectedDevice={selectedDevice}
              isConnected={isConnected}
              mqttConnected={mqttConnected}
            />

            {/* Quick Info Card */}
            <div className={`backdrop-blur-sm rounded-2xl p-6 shadow-2xl ${
              isDark 
                ? 'bg-gradient-to-br from-blue-500/10 to-purple-500/10 border border-blue-500/30' 
                : 'bg-gradient-to-br from-blue-50 to-purple-50 border border-blue-300'
            }`}>
              <div className="flex items-center gap-3 mb-4">
                <Zap className="w-6 h-6 text-blue-400" />
                <h3 className={`text-lg font-bold ${isDark ? 'text-white' : 'text-gray-900'}`}>
                  🚀 Features
                </h3>
              </div>

              <div className="space-y-3">
                <div className={`flex items-start gap-3 ${isDark ? 'text-gray-300' : 'text-gray-700'}`}>
                  <div className="w-2 h-2 bg-blue-400 rounded-full mt-2"></div>
                  <div>
                    <p className="font-semibold">Multi-Device Support</p>
                    <p className="text-sm text-gray-400">Kelola beberapa nomor WhatsApp sekaligus</p>
                  </div>
                </div>

                <div className={`flex items-start gap-3 ${isDark ? 'text-gray-300' : 'text-gray-700'}`}>
                  <div className="w-2 h-2 bg-purple-400 rounded-full mt-2"></div>
                  <div>
                    <p className="font-semibold">Rich Message Types</p>
                    <p className="text-sm text-gray-400">Text, Image, Location, File, Contact</p>
                  </div>
                </div>

                <div className={`flex items-start gap-3 ${isDark ? 'text-gray-300' : 'text-gray-700'}`}>
                  <div className="w-2 h-2 bg-green-400 rounded-full mt-2"></div>
                  <div>
                    <p className="font-semibold">MQTT Auto-Send</p>
                    <p className="text-sm text-gray-400">Fire alerts langsung dikirim via WhatsApp</p>
                  </div>
                </div>

                <div className={`flex items-start gap-3 ${isDark ? 'text-gray-300' : 'text-gray-700'}`}>
                  <div className="w-2 h-2 bg-orange-400 rounded-full mt-2"></div>
                  <div>
                    <p className="font-semibold">Smart Cooldown</p>
                    <p className="text-sm text-gray-400">Prevent spam dengan cooldown mechanism</p>
                  </div>
                </div>

                <div className={`flex items-start gap-3 ${isDark ? 'text-gray-300' : 'text-gray-700'}`}>
                  <div className="w-2 h-2 bg-red-400 rounded-full mt-2"></div>
                  <div>
                    <p className="font-semibold">Real-time Detection Photos</p>
                    <p className="text-sm text-gray-400">Kirim foto fire detection dengan bounding box</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* API Info */}
        <div className={`backdrop-blur-sm rounded-2xl p-6 shadow-2xl ${
          isDark 
            ? 'bg-gray-800/50 border border-gray-700/50' 
            : 'bg-white border border-gray-200'
        }`}>
          <h3 className={`text-lg font-bold mb-4 ${isDark ? 'text-white' : 'text-gray-900'}`}>
            📚 API Information
          </h3>

          <div className="grid md:grid-cols-3 gap-4">
            <div className={`p-4 rounded-xl ${isDark ? 'bg-gray-900/30' : 'bg-gray-50'}`}>
              <p className={`text-sm font-semibold mb-2 ${isDark ? 'text-gray-300' : 'text-gray-700'}`}>
                Base URL
              </p>
              <code className={`text-xs ${isDark ? 'text-blue-400' : 'text-blue-600'}`}>
                {import.meta.env.VITE_WHATSAPP_V2_API_URL || 'http://localhost:3000'}
              </code>
            </div>

            <div className={`p-4 rounded-xl ${isDark ? 'bg-gray-900/30' : 'bg-gray-50'}`}>
              <p className={`text-sm font-semibold mb-2 ${isDark ? 'text-gray-300' : 'text-gray-700'}`}>
                Repository
              </p>
              <a 
                href="https://github.com/aldinokemal/go-whatsapp-web-multidevice" 
                target="_blank" 
                rel="noopener noreferrer"
                className={`text-xs ${isDark ? 'text-green-400 hover:text-green-300' : 'text-green-600 hover:text-green-700'} underline`}
              >
                aldinokemal/go-whatsapp-web-multidevice
              </a>
            </div>

            <div className={`p-4 rounded-xl ${isDark ? 'bg-gray-900/30' : 'bg-gray-50'}`}>
              <p className={`text-sm font-semibold mb-2 ${isDark ? 'text-gray-300' : 'text-gray-700'}`}>
                Technology
              </p>
              <p className={`text-xs ${isDark ? 'text-purple-400' : 'text-purple-600'}`}>
                Go + Whatsmeow Library
              </p>
            </div>
          </div>

          <div className={`mt-4 p-4 rounded-xl ${
            isDark ? 'bg-yellow-500/10 border border-yellow-500/30' : 'bg-yellow-50 border border-yellow-300'
          }`}>
            <p className={`text-sm ${isDark ? 'text-yellow-400' : 'text-yellow-700'}`}>
              ⚠️ <strong>Important:</strong> Pastikan go-whatsapp-web-multidevice API server berjalan di port 3000 sebelum menggunakan fitur ini.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
