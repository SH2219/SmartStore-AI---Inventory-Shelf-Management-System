import { type FormEvent, useMemo, useState } from 'react'
import { toast } from 'react-toastify'
import {
  useCreateStoreMutation,
  useDeleteStoreMutation,
  useGetStoresQuery,
  useRestoreStoreMutation,
  useUpdateStoreMutation,
} from '../features/catalog/catalogApi'
import { Button } from '../components/ui/Button'
import { ConfirmDialog } from '../components/ui/ConfirmDialog'
import { DataTable } from '../components/ui/DataTable'
import { FieldLabel, TextInput } from '../components/ui/Field'
import { Modal } from '../components/ui/Modal'
import { PageHeader } from '../components/ui/PageHeader'
import { getErrorMessage } from '../lib/errors'
import type { Store } from '../types/api'

const emptyForm = { name: '', location: '' }

export function StoresPage() {
  const { data = [], isLoading } = useGetStoresQuery()
  const [createStore, createState] = useCreateStoreMutation()
  const [updateStore, updateState] = useUpdateStoreMutation()
  const [deleteStore, deleteState] = useDeleteStoreMutation()
  const [restoreStore, restoreState] = useRestoreStoreMutation()

  const [open, setOpen] = useState(false)
  const [editing, setEditing] = useState<Store | null>(null)
  const [form, setForm] = useState(emptyForm)
  const [pendingDelete, setPendingDelete] = useState<Store | null>(null)
  const [restoreId, setRestoreId] = useState('')

  const columns = useMemo(
    () => [
      { key: 'id', header: 'ID', render: (row: Store) => row.id },
      { key: 'name', header: 'Name', render: (row: Store) => row.name },
      {
        key: 'location',
        header: 'Location',
        render: (row: Store) => row.location || '—',
      },
      {
        key: 'actions',
        header: 'Actions',
        render: (row: Store) => (
          <div className="flex flex-wrap gap-2">
            <Button
              variant="secondary"
              onClick={() => {
                setEditing(row)
                setForm({ name: row.name, location: row.location || '' })
                setOpen(true)
              }}
            >
              Edit
            </Button>
            <Button variant="danger" onClick={() => setPendingDelete(row)}>
              Soft delete
            </Button>
          </div>
        ),
      },
    ],
    [],
  )

  async function onSubmit(event: FormEvent) {
    event.preventDefault()
    try {
      if (editing) {
        await updateStore({
          id: editing.id,
          body: { name: form.name, location: form.location || null },
        }).unwrap()
        toast.success('Store updated')
      } else {
        await createStore({ name: form.name, location: form.location || null }).unwrap()
        toast.success('Store created')
      }
      setOpen(false)
      setEditing(null)
      setForm(emptyForm)
    } catch (error) {
      toast.error(getErrorMessage(error, 'Could not save store'))
    }
  }

  return (
    <div>
      <PageHeader
        title="Stores"
        subtitle="Create and maintain store tenants. Soft delete keeps records recoverable."
        actions={
          <Button
            onClick={() => {
              setEditing(null)
              setForm(emptyForm)
              setOpen(true)
            }}
          >
            Add store
          </Button>
        }
      />

      <DataTable
        columns={columns}
        rows={data}
        rowKey={(row) => row.id}
        loading={isLoading}
        emptyTitle="No stores yet"
        emptyDescription="Add Demo Store first so inventory and AI answers can be scoped."
      />

      <SurfaceRestore
        restoreId={restoreId}
        setRestoreId={setRestoreId}
        loading={restoreState.isLoading}
        onRestore={async () => {
          try {
            await restoreStore(Number(restoreId)).unwrap()
            toast.success(`Store ${restoreId} restored`)
            setRestoreId('')
          } catch (error) {
            toast.error(getErrorMessage(error, 'Restore failed'))
          }
        }}
      />

      <Modal
        open={open}
        title={editing ? 'Edit store' : 'Add store'}
        onClose={() => setOpen(false)}
        footer={
          <>
            <Button variant="secondary" onClick={() => setOpen(false)} type="button">
              Cancel
            </Button>
            <Button
              form="store-form"
              disabled={createState.isLoading || updateState.isLoading}
            >
              Save
            </Button>
          </>
        }
      >
        <form id="store-form" className="space-y-4" onSubmit={onSubmit}>
          <div>
            <FieldLabel>Name</FieldLabel>
            <TextInput
              value={form.name}
              onChange={(e) => setForm((prev) => ({ ...prev, name: e.target.value }))}
              required
            />
          </div>
          <div>
            <FieldLabel>Location</FieldLabel>
            <TextInput
              value={form.location}
              onChange={(e) => setForm((prev) => ({ ...prev, location: e.target.value }))}
            />
          </div>
        </form>
      </Modal>

      <ConfirmDialog
        open={Boolean(pendingDelete)}
        title="Soft delete store"
        message={`Soft delete “${pendingDelete?.name}”? You can restore it later with the store ID.`}
        loading={deleteState.isLoading}
        onClose={() => setPendingDelete(null)}
        onConfirm={async () => {
          if (!pendingDelete) return
          try {
            await deleteStore(pendingDelete.id).unwrap()
            toast.success('Store soft-deleted')
            setPendingDelete(null)
          } catch (error) {
            toast.error(getErrorMessage(error, 'Delete failed'))
          }
        }}
      />
    </div>
  )
}

function SurfaceRestore({
  restoreId,
  setRestoreId,
  onRestore,
  loading,
}: {
  restoreId: string
  setRestoreId: (value: string) => void
  onRestore: () => void
  loading: boolean
}) {
  return (
    <div className="mt-4 flex flex-col gap-2 rounded-[var(--radius-card)] border border-dashed border-[var(--color-line)] bg-white/80 p-4 backdrop-blur-sm sm:flex-row sm:items-end">
      <div className="flex-1">
        <FieldLabel>Restore soft-deleted store by ID</FieldLabel>
        <TextInput
          value={restoreId}
          onChange={(e) => setRestoreId(e.target.value)}
          placeholder="e.g. 1"
        />
      </div>
      <Button variant="secondary" disabled={!restoreId || loading} onClick={onRestore}>
        Restore
      </Button>
    </div>
  )
}
