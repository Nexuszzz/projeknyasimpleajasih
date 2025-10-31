import { useState } from 'react'
import { Header } from './components/Header'
import { MetricCards } from './components/MetricCards'
import { LiveChart } from './components/LiveChart'
import { ControlPanel } from './components/ControlPanel'
import { LogTable } from './components/LogTable'
import { FireNotification } from './components/FireNotification'
import { FireDetectionGallery } from './components/FireDetectionGallery'
import WhatsAppIntegration from './components/WhatsAppIntegration'
import { useMqttClient } from './hooks/useMqttClient'

type Page = 'dashboard' | 'whatsapp'

function App() {
  // Initialize MQTT client
  useMqttClient()
  
  const [currentPage, setCurrentPage] = useState<Page>('dashboard')

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
      <Header currentPage={currentPage} onPageChange={setCurrentPage} />
      
      {/* Fire Alert Notifications */}
      {currentPage === 'dashboard' && <FireNotification />}
      
      {currentPage === 'dashboard' ? (
        <main className="max-w-[1600px] mx-auto px-4 sm:px-6 lg:px-8 py-8">
          {/* Metric Cards */}
          <section className="mb-8">
            <MetricCards />
          </section>

          {/* Chart and Control Panel */}
          <div className="grid grid-cols-1 xl:grid-cols-3 gap-8 mb-8">
            <section className="xl:col-span-2">
              <LiveChart />
            </section>
            
            <section>
              <ControlPanel />
            </section>
          </div>

          {/* Fire Detection Gallery */}
          <section className="mb-8">
            <FireDetectionGallery />
          </section>

          {/* Log Table */}
          <section>
            <LogTable />
          </section>
        </main>
      ) : (
        <WhatsAppIntegration />
      )}

      {/* Footer */}
      <footer className="border-t border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 mt-12">
        <div className="max-w-[1600px] mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="text-center text-sm text-gray-600 dark:text-gray-400">
            <p>IoT Fire Detection Dashboard v1.0.0</p>
            <p className="mt-1">Built with React + Vite + TypeScript + MQTT</p>
          </div>
        </div>
      </footer>
    </div>
  )
}

export default App
