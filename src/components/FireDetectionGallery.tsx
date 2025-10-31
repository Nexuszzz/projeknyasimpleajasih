import { useState, useEffect } from 'react'
import { Camera, AlertTriangle, RefreshCw, X, Calendar, Image as ImageIcon } from 'lucide-react'
import { useSettings } from './SettingsPanel'

interface FireDetection {
  filename: string
  path: string
  size: number
  timestamp: string
  mtime: number
}

interface FireStats {
  total_detections: number
  recent_detections_24h: number
  detections_by_date: Record<string, number>
}

export function FireDetectionGallery() {
  const settings = useSettings()
  const [detections, setDetections] = useState<FireDetection[]>([])
  const [stats, setStats] = useState<FireStats | null>(null)
  const [loading, setLoading] = useState(true)
  const [selectedImage, setSelectedImage] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)

  const PROXY_URL = 'http://localhost:8080'

  useEffect(() => {
    loadDetections()
    loadStats()

    // Auto refresh based on settings
    const interval = setInterval(() => {
      loadDetections()
      loadStats()
    }, settings.galleryRefreshInterval * 1000)

    return () => clearInterval(interval)
  }, [settings.galleryRefreshInterval])

  const loadDetections = async () => {
    try {
      const response = await fetch(`${PROXY_URL}/api/fire-detections?limit=${settings.maxGalleryImages}`)
      const data = await response.json()
      setDetections(data.detections || [])
      setError(null)
    } catch (err) {
      console.error('Error loading detections:', err)
      setError('Failed to load fire detections')
    } finally {
      setLoading(false)
    }
  }

  const loadStats = async () => {
    try {
      const response = await fetch(`${PROXY_URL}/api/fire-stats`)
      const data = await response.json()
      setStats(data)
    } catch (err) {
      console.error('Error loading stats:', err)
    }
  }

  const handleRefresh = () => {
    setLoading(true)
    loadDetections()
    loadStats()
  }

  // Don't render if disabled in settings
  if (!settings.showFireGallery) {
    return null
  }

  return (
    <div className="bg-white dark:bg-gray-800 rounded-lg shadow-lg">
      {/* Header */}
      <div className="p-6 border-b border-gray-200 dark:border-gray-700">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-red-100 dark:bg-red-900/30 rounded-lg">
              <Camera className="w-6 h-6 text-red-600 dark:text-red-400" />
            </div>
            <div>
              <h2 className="text-xl font-bold text-gray-900 dark:text-white">
                🔥 Fire Detection Gallery
              </h2>
              <p className="text-sm text-gray-600 dark:text-gray-400">
                ESP32-CAM YOLOv10 Detections
              </p>
            </div>
          </div>
          <button
            onClick={handleRefresh}
            disabled={loading}
            className="flex items-center gap-2 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors disabled:opacity-50"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
            Refresh
          </button>
        </div>

        {/* Stats */}
        {stats && (
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mt-4">
            <div className="bg-gradient-to-br from-red-50 to-red-100 dark:from-red-900/20 dark:to-red-800/20 rounded-lg p-4">
              <div className="flex items-center gap-2">
                <AlertTriangle className="w-5 h-5 text-red-600 dark:text-red-400" />
                <span className="text-sm font-medium text-gray-600 dark:text-gray-400">
                  Total Detections
                </span>
              </div>
              <p className="text-3xl font-bold text-red-600 dark:text-red-400 mt-2">
                {stats.total_detections}
              </p>
            </div>

            <div className="bg-gradient-to-br from-orange-50 to-orange-100 dark:from-orange-900/20 dark:to-orange-800/20 rounded-lg p-4">
              <div className="flex items-center gap-2">
                <Calendar className="w-5 h-5 text-orange-600 dark:text-orange-400" />
                <span className="text-sm font-medium text-gray-600 dark:text-gray-400">
                  Last 24 Hours
                </span>
              </div>
              <p className="text-3xl font-bold text-orange-600 dark:text-orange-400 mt-2">
                {stats.recent_detections_24h}
              </p>
            </div>

            <div className="bg-gradient-to-br from-yellow-50 to-yellow-100 dark:from-yellow-900/20 dark:to-yellow-800/20 rounded-lg p-4">
              <div className="flex items-center gap-2">
                <ImageIcon className="w-5 h-5 text-yellow-600 dark:text-yellow-400" />
                <span className="text-sm font-medium text-gray-600 dark:text-gray-400">
                  Recent Images
                </span>
              </div>
              <p className="text-3xl font-bold text-yellow-600 dark:text-yellow-400 mt-2">
                {detections.length}
              </p>
            </div>
          </div>
        )}
      </div>

      {/* Gallery */}
      <div className="p-6">
        {loading && detections.length === 0 ? (
          <div className="flex items-center justify-center py-12">
            <div className="text-center">
              <RefreshCw className="w-12 h-12 text-blue-600 animate-spin mx-auto mb-4" />
              <p className="text-gray-600 dark:text-gray-400">Loading detections...</p>
            </div>
          </div>
        ) : error ? (
          <div className="flex items-center justify-center py-12">
            <div className="text-center">
              <AlertTriangle className="w-12 h-12 text-red-600 mx-auto mb-4" />
              <p className="text-red-600 dark:text-red-400">{error}</p>
              <button
                onClick={handleRefresh}
                className="mt-4 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg"
              >
                Try Again
              </button>
            </div>
          </div>
        ) : detections.length === 0 ? (
          <div className="flex items-center justify-center py-12">
            <div className="text-center">
              <Camera className="w-12 h-12 text-gray-400 mx-auto mb-4" />
              <p className="text-gray-600 dark:text-gray-400">No fire detections yet</p>
              <p className="text-sm text-gray-500 dark:text-gray-500 mt-2">
                Fire detection images will appear here when detected by ESP32-CAM
              </p>
            </div>
          </div>
        ) : (
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4">
            {detections.map((detection) => (
              <div
                key={detection.filename}
                className="group relative aspect-square rounded-lg overflow-hidden bg-gray-100 dark:bg-gray-700 cursor-pointer hover:ring-4 hover:ring-red-500 transition-all"
                onClick={() => setSelectedImage(`${PROXY_URL}${detection.path}`)}
              >
                <img
                  src={`${PROXY_URL}${detection.path}`}
                  alt={`Fire detection ${detection.timestamp}`}
                  className="w-full h-full object-cover transition-transform group-hover:scale-110"
                  loading="lazy"
                />
                <div className="absolute inset-0 bg-gradient-to-t from-black/70 via-transparent to-transparent opacity-0 group-hover:opacity-100 transition-opacity">
                  <div className="absolute bottom-0 left-0 right-0 p-3">
                    <p className="text-white text-xs font-medium truncate">
                      {detection.timestamp}
                    </p>
                  </div>
                </div>
                <div className="absolute top-2 right-2 bg-red-600 text-white text-xs font-bold px-2 py-1 rounded">
                  🔥 FIRE
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Modal for full-size image */}
      {selectedImage && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/90 p-4"
          onClick={() => setSelectedImage(null)}
        >
          <button
            className="absolute top-4 right-4 p-2 bg-white/10 hover:bg-white/20 rounded-full text-white transition-colors"
            onClick={() => setSelectedImage(null)}
          >
            <X className="w-6 h-6" />
          </button>
          <img
            src={selectedImage}
            alt="Fire detection full size"
            className="max-w-full max-h-full object-contain rounded-lg"
            onClick={(e) => e.stopPropagation()}
          />
        </div>
      )}
    </div>
  )
}
