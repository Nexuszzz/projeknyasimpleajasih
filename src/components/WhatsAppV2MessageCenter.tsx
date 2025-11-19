/**
 * WhatsApp V2 Message Center Component
 * Send messages, broadcast, and manage recipients
 */

import { useState, useEffect } from 'react';
import {
  Send,
  Image as ImageIcon,
  FileText,
  MapPin,
  Users,
  UserPlus,
  Trash2,
  CheckCircle2,
  Loader2,
  AlertTriangle,
} from 'lucide-react';
import { MessageService, Utils } from '../services/whatsappV2Service';

interface Recipient {
  id: string;
  phoneNumber: string;
  name: string;
  addedAt: number;
}

interface Props {
  isDark: boolean;
  selectedDevice: string;
  isConnected: boolean;
}

export default function WhatsAppV2MessageCenter({ isDark, selectedDevice, isConnected }: Props) {
  const [recipients, setRecipients] = useState<Recipient[]>([]);
  const [newRecipient, setNewRecipient] = useState({ phone: '', name: '' });
  const [showAddRecipient, setShowAddRecipient] = useState(false);
  
  // Message states
  const [messageText, setMessageText] = useState('');
  const [imageFile, setImageFile] = useState<File | null>(null);
  const [imageCaption, setImageCaption] = useState('');
  const [location, setLocation] = useState({ lat: '', lng: '', address: '' });
  
  const [activeTab, setActiveTab] = useState<'text' | 'image' | 'location'>('text');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  // Load recipients from localStorage
  useEffect(() => {
    const saved = localStorage.getItem('whatsappv2_recipients');
    if (saved) {
      try {
        setRecipients(JSON.parse(saved));
      } catch (e) {
        console.error('Failed to parse recipients:', e);
      }
    }
  }, []);

  // Save recipients to localStorage
  useEffect(() => {
    localStorage.setItem('whatsappv2_recipients', JSON.stringify(recipients));
  }, [recipients]);

  async function handleAddRecipient() {
    if (!newRecipient.phone) {
      alert('Masukkan nomor WhatsApp!');
      return;
    }

    const cleanPhone = Utils.formatPhone(newRecipient.phone);
    
    if (!Utils.isValidPhone(cleanPhone)) {
      alert('Format nomor tidak valid! Gunakan format: 628xxx');
      return;
    }

    // Check duplicate
    if (recipients.find(r => r.phoneNumber === cleanPhone)) {
      alert('Nomor sudah ada dalam daftar!');
      return;
    }

    const recipient: Recipient = {
      id: Date.now().toString(),
      phoneNumber: cleanPhone,
      name: newRecipient.name || cleanPhone,
      addedAt: Date.now(),
    };

    setRecipients([...recipients, recipient]);
    setNewRecipient({ phone: '', name: '' });
    setShowAddRecipient(false);
  }

  function handleRemoveRecipient(id: string) {
    if (!confirm('Hapus penerima ini?')) return;
    setRecipients(recipients.filter(r => r.id !== id));
  }

  async function handleSendText() {
    if (!selectedDevice) {
      setError('Pilih device terlebih dahulu!');
      return;
    }

    if (!isConnected) {
      setError('Device belum terkoneksi!');
      return;
    }

    if (!messageText.trim()) {
      setError('Masukkan pesan!');
      return;
    }

    if (recipients.length === 0) {
      setError('Tambahkan minimal 1 penerima!');
      return;
    }

    setLoading(true);
    setError(null);
    setSuccess(null);

    let successCount = 0;
    let failCount = 0;

    for (const recipient of recipients) {
      try {
        await MessageService.sendText({
          device: selectedDevice,
          phone: recipient.phoneNumber,
          message: messageText,
        });
        successCount++;
        
        // Delay to avoid rate limiting
        await new Promise(resolve => setTimeout(resolve, 1000));
      } catch (err: any) {
        console.error(`Failed to send to ${recipient.phoneNumber}:`, err);
        failCount++;
      }
    }

    setLoading(false);
    setSuccess(`✅ Berhasil: ${successCount} | ❌ Gagal: ${failCount}`);
    
    if (successCount > 0) {
      setMessageText('');
    }
  }

  async function handleSendImage() {
    if (!selectedDevice || !isConnected) {
      setError('Device belum terkoneksi!');
      return;
    }

    if (!imageFile) {
      setError('Pilih gambar terlebih dahulu!');
      return;
    }

    if (recipients.length === 0) {
      setError('Tambahkan minimal 1 penerima!');
      return;
    }

    setLoading(true);
    setError(null);
    setSuccess(null);

    try {
      const imageBase64 = await Utils.fileToBase64(imageFile);
      
      let successCount = 0;
      let failCount = 0;

      for (const recipient of recipients) {
        try {
          await MessageService.sendImage({
            device: selectedDevice,
            phone: recipient.phoneNumber,
            image: imageBase64,
            caption: imageCaption,
          });
          successCount++;
          
          await new Promise(resolve => setTimeout(resolve, 1500));
        } catch (err) {
          console.error(`Failed to send image to ${recipient.phoneNumber}:`, err);
          failCount++;
        }
      }

      setSuccess(`✅ Berhasil: ${successCount} | ❌ Gagal: ${failCount}`);
      
      if (successCount > 0) {
        setImageFile(null);
        setImageCaption('');
      }
    } catch (err: any) {
      setError(err.message || 'Gagal mengirim gambar');
    } finally {
      setLoading(false);
    }
  }

  async function handleSendLocation() {
    if (!selectedDevice || !isConnected) {
      setError('Device belum terkoneksi!');
      return;
    }

    if (!location.lat || !location.lng) {
      setError('Masukkan koordinat lokasi!');
      return;
    }

    if (recipients.length === 0) {
      setError('Tambahkan minimal 1 penerima!');
      return;
    }

    setLoading(true);
    setError(null);
    setSuccess(null);

    let successCount = 0;
    let failCount = 0;

    for (const recipient of recipients) {
      try {
        await MessageService.sendLocation({
          device: selectedDevice,
          phone: recipient.phoneNumber,
          latitude: parseFloat(location.lat),
          longitude: parseFloat(location.lng),
          address: location.address || 'Fire Detection Location',
        });
        successCount++;
        
        await new Promise(resolve => setTimeout(resolve, 1000));
      } catch (err) {
        console.error(`Failed to send location to ${recipient.phoneNumber}:`, err);
        failCount++;
      }
    }

    setLoading(false);
    setSuccess(`✅ Berhasil: ${successCount} | ❌ Gagal: ${failCount}`);
    
    if (successCount > 0) {
      setLocation({ lat: '', lng: '', address: '' });
    }
  }

  return (
    <div className={`backdrop-blur-sm rounded-2xl p-6 shadow-2xl ${
      isDark 
        ? 'bg-gray-800/50 border border-gray-700/50' 
        : 'bg-white border border-gray-200'
    }`}>
      {/* Header */}
      <div className="flex items-center gap-3 mb-6">
        <div className="p-2 bg-purple-500/20 rounded-lg">
          <Send className="w-6 h-6 text-purple-400" />
        </div>
        <div>
          <h2 className={`text-xl font-bold ${isDark ? 'text-white' : 'text-gray-900'}`}>
            Message Center
          </h2>
          <p className={`text-sm ${isDark ? 'text-gray-400' : 'text-gray-600'}`}>
            Kirim pesan ke multiple recipients
          </p>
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
        {/* Left: Recipients */}
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h3 className={`font-semibold ${isDark ? 'text-gray-300' : 'text-gray-700'}`}>
              📧 Recipients ({recipients.length})
            </h3>
            <button
              onClick={() => setShowAddRecipient(!showAddRecipient)}
              className="flex items-center gap-2 px-3 py-1.5 bg-purple-500/20 hover:bg-purple-500/30 text-purple-400 rounded-lg border border-purple-500/30 transition-all text-sm"
            >
              <UserPlus className="w-4 h-4" />
              Add
            </button>
          </div>

          {showAddRecipient && (
            <div className={`p-4 rounded-xl space-y-3 ${
              isDark ? 'bg-gray-900/50 border border-gray-700/50' : 'bg-gray-50 border border-gray-200'
            }`}>
              <input
                type="text"
                value={newRecipient.phone}
                onChange={(e) => setNewRecipient({ ...newRecipient, phone: e.target.value })}
                placeholder="628123456789"
                className={`w-full px-4 py-2 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500 ${
                  isDark 
                    ? 'bg-gray-800/50 border border-gray-600/50 text-white placeholder-gray-500'
                    : 'bg-white border border-gray-300 text-gray-900 placeholder-gray-400'
                }`}
              />
              <input
                type="text"
                value={newRecipient.name}
                onChange={(e) => setNewRecipient({ ...newRecipient, name: e.target.value })}
                placeholder="Name (optional)"
                className={`w-full px-4 py-2 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500 ${
                  isDark 
                    ? 'bg-gray-800/50 border border-gray-600/50 text-white placeholder-gray-500'
                    : 'bg-white border border-gray-300 text-gray-900 placeholder-gray-400'
                }`}
              />
              <div className="flex gap-2">
                <button
                  onClick={handleAddRecipient}
                  className="flex-1 px-4 py-2 bg-purple-500 hover:bg-purple-600 text-white rounded-lg transition-all"
                >
                  Add
                </button>
                <button
                  onClick={() => setShowAddRecipient(false)}
                  className={`px-4 py-2 rounded-lg transition-all ${
                    isDark ? 'bg-gray-700 hover:bg-gray-600 text-white' : 'bg-gray-300 hover:bg-gray-400 text-gray-900'
                  }`}
                >
                  Cancel
                </button>
              </div>
            </div>
          )}

          <div className="space-y-2 max-h-[400px] overflow-y-auto custom-scrollbar">
            {recipients.length === 0 ? (
              <div className={`text-center py-8 rounded-xl ${isDark ? 'bg-gray-900/30' : 'bg-gray-50'}`}>
                <Users className={`w-12 h-12 mx-auto mb-3 ${isDark ? 'text-gray-600' : 'text-gray-400'}`} />
                <p className={isDark ? 'text-gray-400' : 'text-gray-600'}>
                  Belum ada penerima
                </p>
              </div>
            ) : (
              recipients.map((recipient) => (
                <div
                  key={recipient.id}
                  className={`p-3 rounded-lg transition-all group ${
                    isDark 
                      ? 'bg-gray-900/30 hover:bg-gray-900/50' 
                      : 'bg-gray-50 hover:bg-gray-100'
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <div>
                      <p className={`font-medium ${isDark ? 'text-white' : 'text-gray-900'}`}>
                        {recipient.name}
                      </p>
                      <p className={`text-sm ${isDark ? 'text-gray-400' : 'text-gray-600'}`}>
                        +{recipient.phoneNumber}
                      </p>
                    </div>
                    <button
                      onClick={() => handleRemoveRecipient(recipient.id)}
                      className="p-2 bg-red-500/20 hover:bg-red-500/30 text-red-400 rounded-lg opacity-0 group-hover:opacity-100 transition-all"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>

        {/* Right: Message Composer */}
        <div className="space-y-4">
          <h3 className={`font-semibold ${isDark ? 'text-gray-300' : 'text-gray-700'}`}>
            ✉️ Compose Message
          </h3>

          {/* Tab Selector */}
          <div className="flex gap-2">
            <button
              onClick={() => setActiveTab('text')}
              className={`flex-1 flex items-center justify-center gap-2 py-2 rounded-lg font-medium transition-all ${
                activeTab === 'text'
                  ? 'bg-blue-500 text-white'
                  : isDark 
                    ? 'bg-gray-700 text-gray-300 hover:bg-gray-600'
                    : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
              }`}
            >
              <FileText className="w-4 h-4" />
              Text
            </button>
            <button
              onClick={() => setActiveTab('image')}
              className={`flex-1 flex items-center justify-center gap-2 py-2 rounded-lg font-medium transition-all ${
                activeTab === 'image'
                  ? 'bg-purple-500 text-white'
                  : isDark 
                    ? 'bg-gray-700 text-gray-300 hover:bg-gray-600'
                    : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
              }`}
            >
              <ImageIcon className="w-4 h-4" />
              Image
            </button>
            <button
              onClick={() => setActiveTab('location')}
              className={`flex-1 flex items-center justify-center gap-2 py-2 rounded-lg font-medium transition-all ${
                activeTab === 'location'
                  ? 'bg-green-500 text-white'
                  : isDark 
                    ? 'bg-gray-700 text-gray-300 hover:bg-gray-600'
                    : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
              }`}
            >
              <MapPin className="w-4 h-4" />
              Location
            </button>
          </div>

          {/* Text Tab */}
          {activeTab === 'text' && (
            <div className="space-y-3">
              <textarea
                value={messageText}
                onChange={(e) => setMessageText(e.target.value)}
                placeholder="Ketik pesan Anda di sini..."
                rows={8}
                className={`w-full px-4 py-3 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none ${
                  isDark 
                    ? 'bg-gray-900/50 border border-gray-600/50 text-white placeholder-gray-500'
                    : 'bg-white border border-gray-300 text-gray-900 placeholder-gray-400'
                }`}
              />
              
              <button
                onClick={handleSendText}
                disabled={loading || !isConnected}
                className="w-full flex items-center justify-center gap-2 px-6 py-3 bg-gradient-to-r from-blue-500 to-blue-600 hover:from-blue-600 hover:to-blue-700 text-white font-semibold rounded-xl transition-all disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {loading ? (
                  <>
                    <Loader2 className="w-5 h-5 animate-spin" />
                    Sending...
                  </>
                ) : (
                  <>
                    <Send className="w-5 h-5" />
                    Send to {recipients.length} Recipients
                  </>
                )}
              </button>
            </div>
          )}

          {/* Image Tab */}
          {activeTab === 'image' && (
            <div className="space-y-3">
              <div>
                <label className={`block text-sm font-medium mb-2 ${isDark ? 'text-gray-300' : 'text-gray-700'}`}>
                  Select Image
                </label>
                <input
                  type="file"
                  accept="image/*"
                  onChange={(e) => setImageFile(e.target.files?.[0] || null)}
                  className={`w-full px-4 py-2 rounded-lg ${
                    isDark 
                      ? 'bg-gray-900/50 border border-gray-600/50 text-white'
                      : 'bg-white border border-gray-300 text-gray-900'
                  }`}
                />
              </div>

              <div>
                <label className={`block text-sm font-medium mb-2 ${isDark ? 'text-gray-300' : 'text-gray-700'}`}>
                  Caption (optional)
                </label>
                <textarea
                  value={imageCaption}
                  onChange={(e) => setImageCaption(e.target.value)}
                  placeholder="Image caption..."
                  rows={4}
                  className={`w-full px-4 py-3 rounded-xl focus:outline-none focus:ring-2 focus:ring-purple-500 resize-none ${
                    isDark 
                      ? 'bg-gray-900/50 border border-gray-600/50 text-white placeholder-gray-500'
                      : 'bg-white border border-gray-300 text-gray-900 placeholder-gray-400'
                  }`}
                />
              </div>

              <button
                onClick={handleSendImage}
                disabled={loading || !isConnected}
                className="w-full flex items-center justify-center gap-2 px-6 py-3 bg-gradient-to-r from-purple-500 to-purple-600 hover:from-purple-600 hover:to-purple-700 text-white font-semibold rounded-xl transition-all disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {loading ? (
                  <>
                    <Loader2 className="w-5 h-5 animate-spin" />
                    Sending...
                  </>
                ) : (
                  <>
                    <ImageIcon className="w-5 h-5" />
                    Send Image to {recipients.length} Recipients
                  </>
                )}
              </button>
            </div>
          )}

          {/* Location Tab */}
          {activeTab === 'location' && (
            <div className="space-y-3">
              <div>
                <label className={`block text-sm font-medium mb-2 ${isDark ? 'text-gray-300' : 'text-gray-700'}`}>
                  Latitude
                </label>
                <input
                  type="text"
                  value={location.lat}
                  onChange={(e) => setLocation({ ...location, lat: e.target.value })}
                  placeholder="-6.2088"
                  className={`w-full px-4 py-2 rounded-lg focus:outline-none focus:ring-2 focus:ring-green-500 ${
                    isDark 
                      ? 'bg-gray-900/50 border border-gray-600/50 text-white placeholder-gray-500'
                      : 'bg-white border border-gray-300 text-gray-900 placeholder-gray-400'
                  }`}
                />
              </div>

              <div>
                <label className={`block text-sm font-medium mb-2 ${isDark ? 'text-gray-300' : 'text-gray-700'}`}>
                  Longitude
                </label>
                <input
                  type="text"
                  value={location.lng}
                  onChange={(e) => setLocation({ ...location, lng: e.target.value })}
                  placeholder="106.8456"
                  className={`w-full px-4 py-2 rounded-lg focus:outline-none focus:ring-2 focus:ring-green-500 ${
                    isDark 
                      ? 'bg-gray-900/50 border border-gray-600/50 text-white placeholder-gray-500'
                      : 'bg-white border border-gray-300 text-gray-900 placeholder-gray-400'
                  }`}
                />
              </div>

              <div>
                <label className={`block text-sm font-medium mb-2 ${isDark ? 'text-gray-300' : 'text-gray-700'}`}>
                  Address (optional)
                </label>
                <input
                  type="text"
                  value={location.address}
                  onChange={(e) => setLocation({ ...location, address: e.target.value })}
                  placeholder="Fire Detection Location"
                  className={`w-full px-4 py-2 rounded-lg focus:outline-none focus:ring-2 focus:ring-green-500 ${
                    isDark 
                      ? 'bg-gray-900/50 border border-gray-600/50 text-white placeholder-gray-500'
                      : 'bg-white border border-gray-300 text-gray-900 placeholder-gray-400'
                  }`}
                />
              </div>

              <button
                onClick={handleSendLocation}
                disabled={loading || !isConnected}
                className="w-full flex items-center justify-center gap-2 px-6 py-3 bg-gradient-to-r from-green-500 to-green-600 hover:from-green-600 hover:to-green-700 text-white font-semibold rounded-xl transition-all disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {loading ? (
                  <>
                    <Loader2 className="w-5 h-5 animate-spin" />
                    Sending...
                  </>
                ) : (
                  <>
                    <MapPin className="w-5 h-5" />
                    Send Location to {recipients.length} Recipients
                  </>
                )}
              </button>
            </div>
          )}
        </div>
      </div>

      <style>{`
        .custom-scrollbar::-webkit-scrollbar {
          width: 6px;
        }
        .custom-scrollbar::-webkit-scrollbar-track {
          background: rgba(75, 85, 99, 0.2);
          border-radius: 3px;
        }
        .custom-scrollbar::-webkit-scrollbar-thumb {
          background: rgba(107, 114, 128, 0.5);
          border-radius: 3px;
        }
        .custom-scrollbar::-webkit-scrollbar-thumb:hover {
          background: rgba(107, 114, 128, 0.7);
        }
      `}</style>
    </div>
  );
}
