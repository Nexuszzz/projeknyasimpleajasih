/**
 * WhatsApp V2 Manager Component
 * Manages devices, QR codes, connections, and device info
 */

import { useState, useEffect } from 'react';
import {
  Smartphone,
  QrCode,
  Power,
  PowerOff,
  RefreshCw,
  CheckCircle2,
  XCircle,
  Loader2,
  AlertTriangle,
  User,
  Info,
} from 'lucide-react';
import { AppService, UserService, Device, UserInfo, QRCodeResponse } from '../services/whatsappV2Service';

interface Props {
  isDark: boolean;
}

export default function WhatsAppV2Manager({ isDark }: Props) {
  const [devices, setDevices] = useState<Device[]>([]);
  const [selectedDevice, setSelectedDevice] = useState<string>('');
  const [newDevice, setNewDevice] = useState<string>('');
  const [qrCode, setQrCode] = useState<QRCodeResponse | null>(null);
  const [userInfo, setUserInfo] = useState<UserInfo | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  // Fetch devices on mount and every 5 seconds
  useEffect(() => {
    fetchDevices();
    const interval = setInterval(fetchDevices, 5000);
    return () => clearInterval(interval);
  }, []);

  // Fetch user info when device is selected and connected
  useEffect(() => {
    if (selectedDevice) {
      const device = devices.find(d => d.device === selectedDevice);
      if (device?.is_connected) {
        fetchUserInfo(selectedDevice);
      }
    }
  }, [selectedDevice, devices]);

  async function fetchDevices() {
    try {
      const result = await AppService.getDevices();
      setDevices(result.devices || []);
      
      // Auto-select first device if none selected
      if (!selectedDevice && result.devices.length > 0) {
        setSelectedDevice(result.devices[0].device);
      }
    } catch (err) {
      console.error('Failed to fetch devices:', err);
    }
  }

  async function fetchUserInfo(device: string) {
    try {
      const info = await UserService.getInfo(device);
      setUserInfo(info);
    } catch (err) {
      console.error('Failed to fetch user info:', err);
      setUserInfo(null);
    }
  }

  async function handleLogin() {
    if (!newDevice) {
      setError('Masukkan nomor device!');
      return;
    }

    // Validate phone number format
    const cleanPhone = newDevice.replace(/\D/g, '');
    if (!/^628\d{8,13}$/.test(cleanPhone)) {
      setError('Format nomor salah! Gunakan format: 628xxxxxxxxxx');
      return;
    }

    setLoading(true);
    setError(null);
    setSuccess(null);

    try {
      const result = await AppService.login(cleanPhone);
      setQrCode(result);
      setSuccess('QR Code generated! Scan dengan WhatsApp di HP Anda.');
      
      // Auto-refresh devices after 3 seconds
      setTimeout(() => {
        fetchDevices();
        setSelectedDevice(cleanPhone);
      }, 3000);
    } catch (err: any) {
      setError(err.message || 'Gagal generate QR Code');
    } finally {
      setLoading(false);
    }
  }

  async function handleReconnect() {
    if (!selectedDevice) {
      setError('Pilih device terlebih dahulu!');
      return;
    }

    setLoading(true);
    setError(null);
    setSuccess(null);

    try {
      await AppService.reconnect(selectedDevice);
      setSuccess('Reconnecting...');
      setTimeout(fetchDevices, 2000);
    } catch (err: any) {
      setError(err.message || 'Gagal reconnect');
    } finally {
      setLoading(false);
    }
  }

  async function handleLogout() {
    if (!selectedDevice) {
      setError('Pilih device terlebih dahulu!');
      return;
    }

    if (!confirm(`Logout dari device ${selectedDevice}?`)) {
      return;
    }

    setLoading(true);
    setError(null);
    setSuccess(null);

    try {
      await AppService.logout(selectedDevice);
      setSuccess('Device logged out successfully');
      setSelectedDevice('');
      setUserInfo(null);
      setQrCode(null);
      setTimeout(fetchDevices, 1000);
    } catch (err: any) {
      setError(err.message || 'Gagal logout');
    } finally {
      setLoading(false);
    }
  }

  const selectedDeviceData = devices.find(d => d.device === selectedDevice);
  const isConnected = selectedDeviceData?.is_connected || false;

  return (
    <div className={`backdrop-blur-sm rounded-2xl p-6 shadow-2xl ${
      isDark 
        ? 'bg-gray-800/50 border border-gray-700/50' 
        : 'bg-white border border-gray-200'
    }`}>
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="p-2 bg-blue-500/20 rounded-lg">
            <Smartphone className="w-6 h-6 text-blue-400" />
          </div>
          <div>
            <h2 className={`text-xl font-bold ${isDark ? 'text-white' : 'text-gray-900'}`}>
              Device Manager
            </h2>
            <p className={`text-sm ${isDark ? 'text-gray-400' : 'text-gray-600'}`}>
              Kelola koneksi WhatsApp device
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={fetchDevices}
            disabled={loading}
            className={`p-2 rounded-lg transition-all ${
              isDark 
                ? 'bg-gray-700/50 hover:bg-gray-700 text-gray-300'
                : 'bg-gray-100 hover:bg-gray-200 text-gray-700'
            }`}
            title="Refresh devices"
          >
            <RefreshCw className={`w-5 h-5 ${loading ? 'animate-spin' : ''}`} />
          </button>
        </div>
      </div>

      {/* Error/Success Messages */}
      {error && (
        <div className="mb-4 p-4 bg-red-500/10 border border-red-500/30 rounded-xl">
          <div className="flex items-start gap-3">
            <AlertTriangle className="w-5 h-5 text-red-400 flex-shrink-0 mt-0.5" />
            <p className="text-sm text-red-400">{error}</p>
          </div>
        </div>
      )}

      {success && (
        <div className="mb-4 p-4 bg-green-500/10 border border-green-500/30 rounded-xl">
          <div className="flex items-start gap-3">
            <CheckCircle2 className="w-5 h-5 text-green-400 flex-shrink-0 mt-0.5" />
            <p className="text-sm text-green-400">{success}</p>
          </div>
        </div>
      )}

      <div className="grid lg:grid-cols-2 gap-6">
        {/* Left Panel: Add Device */}
        <div className="space-y-4">
          <h3 className={`font-semibold text-sm ${isDark ? 'text-gray-300' : 'text-gray-700'}`}>
            ➕ Add New Device
          </h3>

          <div className="space-y-3">
            <div>
              <label className={`block text-sm font-medium mb-2 ${isDark ? 'text-gray-300' : 'text-gray-700'}`}>
                Nomor Device
              </label>
              <input
                type="text"
                value={newDevice}
                onChange={(e) => setNewDevice(e.target.value)}
                placeholder="628123456789"
                className={`w-full px-4 py-3 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 ${
                  isDark 
                    ? 'bg-gray-900/50 border border-gray-600/50 text-white placeholder-gray-500'
                    : 'bg-white border border-gray-300 text-gray-900 placeholder-gray-400'
                }`}
              />
              <p className={`mt-1 text-xs ${isDark ? 'text-gray-400' : 'text-gray-600'}`}>
                Format: 628xxx (tanpa + atau spasi)
              </p>
            </div>

            <button
              onClick={handleLogin}
              disabled={loading || !newDevice}
              className="w-full flex items-center justify-center gap-2 px-6 py-3 bg-gradient-to-r from-blue-500 to-blue-600 hover:from-blue-600 hover:to-blue-700 text-white font-semibold rounded-xl transition-all duration-300 transform hover:scale-[1.02] disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none shadow-lg shadow-blue-500/30"
            >
              {loading ? (
                <>
                  <Loader2 className="w-5 h-5 animate-spin" />
                  Generating...
                </>
              ) : (
                <>
                  <QrCode className="w-5 h-5" />
                  Generate QR Code
                </>
              )}
            </button>
          </div>

          {/* QR Code Display */}
          {qrCode && (
            <div className="animate-fade-in p-4 bg-gradient-to-br from-blue-500/20 to-purple-500/20 rounded-xl border border-blue-500/30">
              <div className="flex items-center gap-3 mb-3">
                <QrCode className="w-5 h-5 text-blue-400 animate-pulse" />
                <h4 className={`font-semibold ${isDark ? 'text-white' : 'text-gray-900'}`}>
                  Scan QR Code
                </h4>
              </div>
              
              <div className="flex justify-center p-4 bg-white rounded-xl mb-3">
                <img
                  src={qrCode.qr_code}
                  alt="QR Code"
                  className="w-48 h-48"
                />
              </div>

              <div className="text-center">
                <p className={`text-sm ${isDark ? 'text-gray-300' : 'text-gray-700'} mb-1`}>
                  Scan dengan WhatsApp di HP
                </p>
                <p className={`text-xs ${isDark ? 'text-gray-400' : 'text-gray-600'}`}>
                  WhatsApp → Linked Devices → Link a Device
                </p>
                <p className={`text-xs mt-2 ${isDark ? 'text-yellow-400' : 'text-yellow-600'}`}>
                  ⏱️ Expires in {qrCode.timeout}s
                </p>
              </div>
            </div>
          )}
        </div>

        {/* Right Panel: Device List & Info */}
        <div className="space-y-4">
          <h3 className={`font-semibold text-sm ${isDark ? 'text-gray-300' : 'text-gray-700'}`}>
            📱 Connected Devices ({devices.length})
          </h3>

          {devices.length === 0 ? (
            <div className={`text-center py-8 rounded-xl ${
              isDark ? 'bg-gray-900/30' : 'bg-gray-50'
            }`}>
              <Smartphone className={`w-12 h-12 mx-auto mb-3 ${isDark ? 'text-gray-600' : 'text-gray-400'}`} />
              <p className={isDark ? 'text-gray-400' : 'text-gray-600'}>
                Belum ada device terkoneksi
              </p>
            </div>
          ) : (
            <div className="space-y-3">
              {devices.map((device) => (
                <div
                  key={device.device}
                  onClick={() => setSelectedDevice(device.device)}
                  className={`p-4 rounded-xl cursor-pointer transition-all ${
                    selectedDevice === device.device
                      ? isDark
                        ? 'bg-blue-500/20 border-2 border-blue-500/50'
                        : 'bg-blue-50 border-2 border-blue-500/50'
                      : isDark
                        ? 'bg-gray-900/30 border border-gray-700/50 hover:border-gray-600/50'
                        : 'bg-gray-50 border border-gray-200 hover:border-gray-300'
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className={`p-2 rounded-lg ${
                        device.is_connected 
                          ? 'bg-green-500/20' 
                          : 'bg-red-500/20'
                      }`}>
                        <Smartphone className={`w-5 h-5 ${
                          device.is_connected ? 'text-green-400' : 'text-red-400'
                        }`} />
                      </div>
                      
                      <div>
                        <p className={`font-semibold ${isDark ? 'text-white' : 'text-gray-900'}`}>
                          {device.name || device.device}
                        </p>
                        <p className={`text-sm ${isDark ? 'text-gray-400' : 'text-gray-600'}`}>
                          {device.device}
                        </p>
                      </div>
                    </div>

                    <div className="flex items-center gap-2">
                      {device.is_connected ? (
                        <CheckCircle2 className="w-5 h-5 text-green-400" />
                      ) : (
                        <XCircle className="w-5 h-5 text-red-400" />
                      )}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* Selected Device Actions */}
          {selectedDevice && (
            <div className="space-y-3 animate-fade-in">
              <div className={`p-4 rounded-xl ${
                isDark ? 'bg-gray-900/30' : 'bg-gray-50'
              }`}>
                <div className="flex items-center gap-2 mb-3">
                  <Info className="w-4 h-4 text-blue-400" />
                  <h4 className={`font-semibold text-sm ${isDark ? 'text-white' : 'text-gray-900'}`}>
                    Device Actions
                  </h4>
                </div>

                <div className="grid grid-cols-2 gap-2">
                  <button
                    onClick={handleReconnect}
                    disabled={loading || isConnected}
                    className={`flex items-center justify-center gap-2 px-4 py-2 rounded-lg font-medium transition-all ${
                      isDark
                        ? 'bg-yellow-500/20 hover:bg-yellow-500/30 text-yellow-400 border border-yellow-500/30'
                        : 'bg-yellow-50 hover:bg-yellow-100 text-yellow-700 border border-yellow-300'
                    } disabled:opacity-50 disabled:cursor-not-allowed`}
                  >
                    <Power className="w-4 h-4" />
                    Reconnect
                  </button>

                  <button
                    onClick={handleLogout}
                    disabled={loading}
                    className={`flex items-center justify-center gap-2 px-4 py-2 rounded-lg font-medium transition-all ${
                      isDark
                        ? 'bg-red-500/20 hover:bg-red-500/30 text-red-400 border border-red-500/30'
                        : 'bg-red-50 hover:bg-red-100 text-red-700 border border-red-300'
                    } disabled:opacity-50 disabled:cursor-not-allowed`}
                  >
                    <PowerOff className="w-4 h-4" />
                    Logout
                  </button>
                </div>
              </div>

              {/* User Info Display */}
              {userInfo && isConnected && (
                <div className={`p-4 rounded-xl ${
                  isDark ? 'bg-green-500/10 border border-green-500/30' : 'bg-green-50 border border-green-300'
                }`}>
                  <div className="flex items-center gap-2 mb-3">
                    <User className="w-4 h-4 text-green-400" />
                    <h4 className={`font-semibold text-sm ${isDark ? 'text-white' : 'text-gray-900'}`}>
                      User Info
                    </h4>
                  </div>
                  
                  <div className="space-y-2 text-sm">
                    <div className="flex justify-between">
                      <span className={isDark ? 'text-gray-400' : 'text-gray-600'}>Phone:</span>
                      <span className={`font-medium ${isDark ? 'text-white' : 'text-gray-900'}`}>
                        +{userInfo.phone}
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span className={isDark ? 'text-gray-400' : 'text-gray-600'}>Name:</span>
                      <span className={`font-medium ${isDark ? 'text-white' : 'text-gray-900'}`}>
                        {userInfo.name || 'N/A'}
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span className={isDark ? 'text-gray-400' : 'text-gray-600'}>Display:</span>
                      <span className={`font-medium ${isDark ? 'text-white' : 'text-gray-900'}`}>
                        {userInfo.push_name}
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span className={isDark ? 'text-gray-400' : 'text-gray-600'}>Platform:</span>
                      <span className={`font-medium ${isDark ? 'text-white' : 'text-gray-900'}`}>
                        {userInfo.platform}
                      </span>
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>

      <style>{`
        @keyframes fade-in {
          from { opacity: 0; transform: translateY(10px); }
          to { opacity: 1; transform: translateY(0); }
        }
        .animate-fade-in {
          animation: fade-in 0.3s ease-out;
        }
      `}</style>
    </div>
  );
}
