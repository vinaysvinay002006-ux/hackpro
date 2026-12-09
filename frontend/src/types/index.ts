export type RoleKey =
  | 'athlete'
  | 'parent'
  | 'coach'
  | 'academy'
  | 'sponsor'
  | 'government'
  | 'safety_officer'
  | 'verification_officer'
  | 'admin'

export interface UserSummary {
  id: string
  email: string
  full_name: string
  phone: string
  role: RoleKey
  role_display: string
  status: string
  state: string
  district: string
}

export interface SportItem {
  id: number
  name: string
  category: string
  supports_ai_analysis: boolean
  description: string
}

export interface NotificationItem {
  id: string
  title: string
  message: string
  category: string
  is_read: boolean
  created_at: string
}
