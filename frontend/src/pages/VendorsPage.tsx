import { type FormEvent, useMemo, useState } from 'react'
import { toast } from 'react-toastify'
import {
  useCreateVendorMutation,
  useDeleteVendorMutation,
  useGetVendorsQuery,
  useRestoreVendorMutation,
  useUpdateVendorMutation,
} from '../features/catalog/catalogApi'
import { Button } from '../components/ui/Button'
import { ConfirmDialog } from '../components/ui/ConfirmDialog'
import { DataTable } from '../components/ui/DataTable'
import { FieldLabel, TextInput } from '../components/ui/Field'
import { Modal } from '../components/ui/Modal'
import { PageHeader } from '../components/ui/PageHeader'
import { getErrorMessage } from '../lib/errors'
import type { Vendor } from '../types/api'

const emptyForm = { name: '', contact: '' }

export function VendorsPage() {
  const { data = [], isLoading } = useGetVendorsQuery()
  const [createVendor, createState] = useCreateVendorMutation()
  const [updateVendor, updateState] = useUpdateVendorMutation()
  const [deleteVendor, deleteState] = useDeleteVendorMutation()
  const [restoreVendor, restoreState] = useRestoreVendorMutation()
  const [open, setOpen] = useState(false)
  const [editing, setEditing] = useState<Vendor | null>(null)
  const [form, setForm] = useState(emptyForm)
  const [pendingDelete, setPendingDelete] = useState<Vendor | null>(null)
  const [restoreId, setRestoreId] = useState('')

  const columns = useMemo(
    () => [
      { key: 'id', header: 'ID', render: (row: Vendor) => row.id },
      { key: 'name', header: 'Vendor', render: (row: Vendor) => row.name },
      { key: 'contact', header: 'Contact', render: (row: Vendor) => row.contact || '—' },
      {
        key: 'actions',
        header: 'Actions',
        render: (row: Vendor) => (
          <div className="flex flex-wrap gap-2">
            <Button
              variant="secondary"
              onClick={() => {
                setEditing(row)
                setForm({ name: row.name, contact: row.contact || '' })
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
    const body = { name: form.name, contact: form.contact || null }
    try {
      if (editing) {
        await updateVendor({ id: editing.id, body }).unwrap()
        toast.success('Vendor updated')
      } else {
        await createVendor(body).unwrap()
        toast.success('Vendor created')
      }
      setOpen(false)
      setEditing(null)
      setForm(emptyForm)
    } catch (error) {
      toast.error(getErrorMessage(error, 'Could not save vendor'))
    }
  }

  return (
    <div>
      <PageHeader
        title="Vendors"
        subtitle="Supplier records used by purchase workflows."
        actions={
          <Button
            onClick={() => {
              setEditing(null)
              setForm(emptyForm)
              setOpen(true)
            }}
          >
            Add vendor
          </Button>
        }
      />

      <DataTable
        columns={columns}
        rows={data}
        rowKey={(row) => row.id}
        loading={isLoading}
        emptyTitle="No vendors"
        emptyDescription="Add a supplier before recording purchases."
      />

      <div className="mt-4 flex flex-col gap-2 rounded-[var(--radius-card)] border border-dashed border-[var(--color-line)] bg-white/80 p-4 backdrop-blur-sm sm:flex-row sm:items-end">
        <div className="flex-1">
          <FieldLabel>Restore soft-deleted vendor by ID</FieldLabel>
          <TextInput value={restoreId} onChange={(e) => setRestoreId(e.target.value)} />
        </div>
        <Button
          variant="secondary"
          disabled={!restoreId || restoreState.isLoading}
          onClick={async () => {
            try {
              await restoreVendor(Number(restoreId)).unwrap()
              toast.success('Vendor restored')
              setRestoreId('')
            } catch (error) {
              toast.error(getErrorMessage(error, 'Restore failed'))
            }
          }}
        >
          Restore
        </Button>
      </div>

      <Modal
        open={open}
        title={editing ? 'Edit vendor' : 'Add vendor'}
        onClose={() => setOpen(false)}
        footer={
          <>
            <Button variant="secondary" onClick={() => setOpen(false)} type="button">
              Cancel
            </Button>
            <Button form="vendor-form" disabled={createState.isLoading || updateState.isLoading}>
              Save
            </Button>
          </>
        }
      >
        <form id="vendor-form" className="space-y-4" onSubmit={onSubmit}>
          <div>
            <FieldLabel>Name</FieldLabel>
            <TextInput
              value={form.name}
              onChange={(e) => setForm((prev) => ({ ...prev, name: e.target.value }))}
              required
            />
          </div>
          <div>
            <FieldLabel>Contact</FieldLabel>
            <TextInput
              value={form.contact}
              onChange={(e) => setForm((prev) => ({ ...prev, contact: e.target.value }))}
            />
          </div>
        </form>
      </Modal>

      <ConfirmDialog
        open={Boolean(pendingDelete)}
        title="Soft delete vendor"
        message={`Soft delete “${pendingDelete?.name}”?`}
        loading={deleteState.isLoading}
        onClose={() => setPendingDelete(null)}
        onConfirm={async () => {
          if (!pendingDelete) return
          try {
            await deleteVendor(pendingDelete.id).unwrap()
            toast.success('Vendor soft-deleted')
            setPendingDelete(null)
          } catch (error) {
            toast.error(getErrorMessage(error, 'Delete failed'))
          }
        }}
      />
    </div>
  )
}
