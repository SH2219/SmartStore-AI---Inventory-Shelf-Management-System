import { createSlice, type PayloadAction } from '@reduxjs/toolkit'
import type { User } from '../../types/api'

type AuthState = {
  accessToken: string | null
  refreshToken: string | null
  user: User | null
}

const storedAccess = localStorage.getItem('smartstore_access_token')
const storedRefresh = localStorage.getItem('smartstore_refresh_token')

const initialState: AuthState = {
  accessToken: storedAccess,
  refreshToken: storedRefresh,
  user: null,
}

const authSlice = createSlice({
  name: 'auth',
  initialState,
  reducers: {
    setCredentials(
      state,
      action: PayloadAction<{ accessToken: string; refreshToken: string }>,
    ) {
      state.accessToken = action.payload.accessToken
      state.refreshToken = action.payload.refreshToken
      localStorage.setItem('smartstore_access_token', action.payload.accessToken)
      localStorage.setItem('smartstore_refresh_token', action.payload.refreshToken)
    },
    setUser(state, action: PayloadAction<User | null>) {
      state.user = action.payload
    },
    logout(state) {
      state.accessToken = null
      state.refreshToken = null
      state.user = null
      localStorage.removeItem('smartstore_access_token')
      localStorage.removeItem('smartstore_refresh_token')
    },
  },
})

export const { setCredentials, setUser, logout } = authSlice.actions
export default authSlice.reducer
