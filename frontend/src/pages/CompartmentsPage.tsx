import { type FormEvent, useMemo, useState } from 'react'
import { toast } from 'react-toastify'
import {
  useCreateCompartmentMutation,
  useDeleteCompartmentMutation,
  useGetCompartmentsQuery,
  useGetStoresQuery,
  useUpdateCompartmentMutation,
} from '../features/catalog/catalogApi'
import { Button } from '../components/ui/Button'
import { ConfirmDialog } from '../components/ui/ConfirmDialog'
import { DataTable } from '../components/ui/DataTable'
import { FieldLabel, SelectInput, TextInput } from '../components/ui/Field'
import { Modal } from '../components/ui/Modal'
import { PageHeader } from '../components/ui/PageHeader'
import { getErrorMessage } from '../lib/errors'
import type { Compartment } from '../types/api'

const emptyForm = { name: '', capacity: '', store_id: '' }

export function CompartmentsPage() {
  const { data = [], isLoading } = useGetCompartmentsQuery()
  const { data: stores = [] } = useGetStoresQuery()
  const [createCompartment, createState] = useCreateCompartmentMutation()
  const [updateCompartment, updateState] = useUpdateCompartmentMutation()
  const [deleteCompartment, deleteState] = useDeleteCompartmentMutation()
  const [open, setOpen] = useState(false)
  const [editing, setEditing] = useState<Compartment | null>(null)
  const [form, setForm] = useState(emptyForm)
  const [pendingDelete, setPendingDelete] = useState<Compartment | null>(null)

  const storeName = useMemo(() => {
    const map = new Map(stores.map((item) => [item.id, item.name]))
    return (id: number) => map.get(id) || `Store #${id}`
  }, [stores])

  const columns = useMemo(
    () => [
      { key: 'id', header: 'ID', render: (row: Compartment) => row.id },
      { key: 'name', header: 'Compartment', render: (row: Compartment) => row.name },
      {
        key: 'store',
        header: 'Store',
        render: (row: Compartment) => storeName(row.store_id),
      },
      {
        key: 'capacity',
        header: 'Capacity',
        render: (row: Compartment) => row.capacity ?? '—',
      },
      {
        key: 'actions',
        header: 'Actions',
        render: (row: Compartment) => (
          <div className="flex flex-wrap gap-2">
            <Button
              variant="secondary"
              onClick={() => {
                setEditing(row)
                setForm({
                  name: row.name,
                  capacity: row.capacity != null ? String(row.capacity) : '',
                  store_id: String(row.store_id),
                })
                setOpen(true)
              }}
            >
              Edit
            </Button>
            <Button variant="danger" onClick={() => setPendingDelete(row)}>
              Delete
            </Button>
          </div>
        ),
      },
    ],
    [storeName],
  )

  async function onSubmit(event: FormEvent) {
    event.preventDefault()
    const body = {
      name: form.name,
      store_id: Number(form.store_id),
      capacity: form.capacity ? Number(form.capacity) : null,
    }
    try {
      if (editing) {
        await updateCompartment({ id: editing.id, body }).unwrap()
        toast.success('Compartment updated')
      } else {
        await createCompartment(body).unwrap()
        toast.success('Compartment created')
      }
      setOpen(false)
      setEditing(null)
      setForm(emptyForm)
    } catch (error) {
      toast.error(getErrorMessage(error, 'Could not save compartment'))
    }
  }

  return (
    <div>
      <PageHeader
        title="Compartments"
        subtitle="Shelves and cold areas such as COLD-A or RECEIVING-1."
        actions={
          <Button
            onClick={() => {
              setEditing(null)
              setForm({
                ...emptyForm,
                store_id: stores[0] ? String(stores[0].id) : '',
              })
              setOpen(true)
            }}
          >
            Add compartment
          </Button>
        }
      />

      <DataTable
        columns={columns}
        rows={data}
        rowKey={(row) => row.id}
        loading={isLoading}
        emptyTitle="No compartments"
        emptyDescription="Create COLD-A and RECEIVING-1 for Demo Store to match knowledge policy."
      />

      <Modal
        open={open}
        title={editing ? 'Edit compartment' : 'Add compartment'}
        onClose={() => setOpen(false)}
        footer={
          <>
            <Button variant="secondary" onClick={() => setOpen(false)} type="button">
              Cancel
            </Button>
            <Button
              form="compartment-form"
              disabled={createState.isLoading || updateState.isLoading}
            >
              Save
            </Button>
          </>
        }
      >
        <form id="compartment-form" className="space-y-4" onSubmit={onSubmit}>
          <div>
            <FieldLabel>Name</FieldLabel>
            <TextInput
              value={form.name}
              onChange={(e) => setForm((prev) => ({ ...prev, name: e.target.value }))}
              required
            />
          </div>
          <div>
            <FieldLabel>Store</FieldLabel>
            <SelectInput
              value={form.store_id}
              onChange={(e) => setForm((prev) => ({ ...prev, store_id: e.target.value }))}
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
            <FieldLabel>Capacity</FieldLabel>
            <TextInput
              type="number"
              min={0}
              value={form.capacity}
              onChange={(e) => setForm((prev) => ({ ...prev, capacity: e.target.value }))}
            />
          </div>
        </form>
      </Modal>

      <ConfirmDialog
        open={Boolean(pendingDelete)}
        title="Delete compartment"
        message={`Delete “${pendingDelete?.name}”? This compartment endpoint does not expose restore.`}
        loading={deleteState.isLoading}
        onClose={() => setPendingDelete(null)}
        onConfirm={async () => {
          if (!pendingDelete) return
          try {
            await deleteCompartment(pendingDelete.id).unwrap()
            toast.success('Compartment deleted')
            setPendingDelete(null)
          } catch (error) {
            toast.error(getErrorMessage(error, 'Delete failed'))
          }
        }}
      />
    </div>
  )
}
