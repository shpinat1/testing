import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import { api } from '@/lib/api'

export interface User {
  id: number
  email: string
  role: string
  created_at: string
}

interface AuthState {
  user: User | null
  isAuthenticated: boolean
  login: (email: string, password: string) => Promise<void>
  register: (email: string, password: string, role: string) => Promise<void>
  logout: () => void
  refreshToken: () => Promise<void>
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      user: null,
      isAuthenticated: false,

      login: async (email: string, password: string) => {
        try {
          const response = await api.post('/auth/login', { email, password })
          const { access_token, refresh_token } = response.data
          
          // Store tokens
          localStorage.setItem('access_token', access_token)
          localStorage.setItem('refresh_token', refresh_token)
          
          // Get user info
          const userResponse = await api.get('/auth/me', {
            headers: { Authorization: `Bearer ${access_token}` }
          })
          
          set({
            user: userResponse.data,
            isAuthenticated: true
          })
        } catch (error) {
          console.error('Login failed:', error)
          throw error
        }
      },

      register: async (email: string, password: string, role: string) => {
        try {
          const response = await api.post('/auth/register', { email, password, role })
          const { access_token, refresh_token } = response.data
          
          // Store tokens
          localStorage.setItem('access_token', access_token)
          localStorage.setItem('refresh_token', refresh_token)
          
          // Get user info
          const userResponse = await api.get('/auth/me', {
            headers: { Authorization: `Bearer ${access_token}` }
          })
          
          set({
            user: userResponse.data,
            isAuthenticated: true
          })
        } catch (error) {
          console.error('Registration failed:', error)
          throw error
        }
      },

      logout: () => {
        localStorage.removeItem('access_token')
        localStorage.removeItem('refresh_token')
        set({
          user: null,
          isAuthenticated: false
        })
      },

      refreshToken: async () => {
        try {
          const refresh_token = localStorage.getItem('refresh_token')
          if (!refresh_token) {
            throw new Error('No refresh token')
          }
          
          const response = await api.post('/auth/refresh', { refresh_token })
          const { access_token } = response.data
          
          localStorage.setItem('access_token', access_token)
        } catch (error) {
          console.error('Token refresh failed:', error)
          get().logout()
        }
      }
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({ user: state.user, isAuthenticated: state.isAuthenticated })
    }
  )
)