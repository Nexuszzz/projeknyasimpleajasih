import { z } from 'zod'

// Zod schema for telemetry payload validation
export const TelemetryPayloadSchema = z.object({
  id: z.string().default('unknown'),
  t: z.number().nullable().default(null),
  h: z.number().nullable().default(null),
  gasA: z.number().int().min(0).max(4095).nullable().default(null),
  // Accept both boolean and number for gasD (ESP32 sends boolean)
  gasD: z.union([z.boolean(), z.number().int().min(0).max(1)]).nullable().default(null)
    .transform(val => typeof val === 'boolean' ? (val ? 1 : 0) : val),
  alarm: z.boolean().default(false),
  // Optional fields from ESP32
  gasMv: z.number().optional(),
  flame: z.boolean().optional(),
}).passthrough() // Allow additional fields without failing validation

export type TelemetryPayload = z.infer<typeof TelemetryPayloadSchema>

export interface TelemetryData extends TelemetryPayload {
  timestamp: Date
  rawJson?: string
}

export type ConnectionStatus = 'connected' | 'connecting' | 'disconnected' | 'error'

export interface MqttConfig {
  url: string
  username: string
  password: string
  topicPub: string
  topicCmd: string
  topicStatus: string
}

export type TimeRange = 'live' | '1h' | '6h' | '24h' | 'all'

export interface ChartDataPoint {
  timestamp: number
  t: number | null
  h: number | null
  gasA: number | null
}

export type Theme = 'light' | 'dark'

export interface AppPreferences {
  theme: Theme
  gasThreshold: number
  muteAlarms: boolean
  muteUntil?: number
}
