import { type FormEvent, useState } from 'react'
import { toast } from 'react-toastify'
import { useAskAiMutation } from '../features/ai/aiApi'
import { useGetStoresQuery } from '../features/catalog/catalogApi'
import { Button } from '../components/ui/Button'
import { FieldLabel, SelectInput, TextArea } from '../components/ui/Field'
import { PageHeader } from '../components/ui/PageHeader'
import { StatusBadge } from '../components/ui/StatusBadge'
import { SurfaceCard } from '../components/ui/SurfaceCard'
import { getErrorMessage } from '../lib/errors'

export function AiAskPage() {
  const { data: stores = [] } = useGetStoresQuery()
  const [askAi, { data, isLoading }] = useAskAiMutation()
  const [storeId, setStoreId] = useState('')
  const [question, setQuestion] = useState(
    'How should I place newly arrived milk?',
  )

  async function onSubmit(event: FormEvent) {
    event.preventDefault()
    if (!storeId) {
      toast.error('Choose a store first')
      return
    }
    try {
      await askAi({
        store_id: Number(storeId),
        question,
        top_k: 5,
      }).unwrap()
      toast.success('Answer ready')
    } catch (error) {
      toast.error(getErrorMessage(error, 'AI request failed'))
    }
  }

  return (
    <div>
      <PageHeader
        title="AI Ask"
        subtitle="Grounded answers from indexed store policy and global shelf guidelines."
      />

      <div className="grid gap-4 lg:grid-cols-[360px_1fr]">
        <SurfaceCard className="p-5 sm:p-6">
          <form className="space-y-4" onSubmit={onSubmit}>
            <div>
              <FieldLabel>Store</FieldLabel>
              <SelectInput
                value={storeId}
                onChange={(e) => setStoreId(e.target.value)}
                required
              >
                <option value="">Select store</option>
                {stores.map((store) => (
                  <option key={store.id} value={store.id}>
                    {store.name}
                  </option>
                ))}
              </SelectInput>
            </div>
            <div>
              <FieldLabel>Question</FieldLabel>
              <TextArea
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
                required
                minLength={3}
              />
            </div>
            <Button className="w-full" disabled={isLoading}>
              {isLoading ? 'Asking…' : 'Ask SmartStore AI'}
            </Button>
          </form>
        </SurfaceCard>

        <div className="space-y-4">
          <SurfaceCard className="p-5 sm:p-6">
            <div className="flex flex-wrap items-center gap-2">
              <h2 className="text-base font-semibold tracking-tight">Answer</h2>
              {data ? (
                <>
                  <StatusBadge
                    label={data.used_llm ? 'LLM' : 'Fallback'}
                    tone={data.used_llm ? 'success' : 'warning'}
                  />
                  <StatusBadge label={data.retrieval_strategy} />
                </>
              ) : null}
            </div>
            <p className="mt-3 whitespace-pre-wrap text-sm leading-6 text-[var(--color-ink)]">
              {data?.answer || 'Ask a question to see a grounded response here.'}
            </p>
          </SurfaceCard>

          {data?.suggestions?.length ? (
            <SurfaceCard className="p-5">
              <h2 className="text-base font-semibold">Suggestions</h2>
              <ul className="mt-3 space-y-2 text-sm text-[var(--color-muted)]">
                {data.suggestions.map((item) => (
                  <li key={item} className="rounded-[var(--radius-control)] bg-[#f5f6f8] px-3.5 py-2.5">
                    {item}
                  </li>
                ))}
              </ul>
            </SurfaceCard>
          ) : null}

          {data?.context_chunks?.length ? (
            <SurfaceCard className="overflow-hidden">
              <div className="border-b border-[var(--color-line)] px-5 py-4">
                <h2 className="text-base font-semibold">Retrieved sources</h2>
              </div>
              <div className="divide-y divide-[var(--color-line)]">
                {data.context_chunks.map((chunk) => (
                  <div key={chunk.chunk_id} className="px-5 py-4">
                    <div className="flex flex-wrap items-center gap-2">
                      <p className="text-sm font-medium">{chunk.title}</p>
                      <StatusBadge label={chunk.scope || 'source'} />
                      <span className="text-xs text-[var(--color-muted)]">
                        score {chunk.score.toFixed(3)}
                      </span>
                    </div>
                    <p className="mt-1 text-xs text-[var(--color-muted)]">{chunk.source}</p>
                    <p className="mt-2 whitespace-pre-wrap text-sm text-[var(--color-ink)]">
                      {chunk.content}
                    </p>
                  </div>
                ))}
              </div>
            </SurfaceCard>
          ) : null}
        </div>
      </div>
    </div>
  )
}
