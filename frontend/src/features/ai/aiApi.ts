import { baseApi } from '../../services/baseApi'
import type { AIAskResponse } from '../../types/api'

export const aiApi = baseApi.injectEndpoints({
  endpoints: (builder) => ({
    askAi: builder.mutation<
      AIAskResponse,
      { store_id: number; question: string; top_k?: number }
    >({
      query: (body) => ({
        url: '/ai/ask',
        method: 'POST',
        body,
      }),
    }),
  }),
})

export const { useAskAiMutation } = aiApi
