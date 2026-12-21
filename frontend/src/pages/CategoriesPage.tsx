import { type FormEvent, useMemo, useState } from 'react'
import { toast } from 'react-toastify'
import {
  useCreateCategoryMutation,
  useDeleteCategoryMutation,
  useGetCategoriesQuery,
  useRestoreCategoryMutation,
  useUpdateCategoryMutation,
} from '../features/catalog/catalogApi'
import { Button } from '../components/ui/Button'
import { ConfirmDialog } from '../components/ui/ConfirmDialog'
import { DataTable } from '../components/ui/DataTable'
import { FieldLabel, TextInput } from '../components/ui/Field'
import { Modal } from '../components/ui/Modal'
import { PageHeader } from '../components/ui/PageHeader'
import { getErrorMessage } from '../lib/errors'
import type { Category } from '../types/api'

export function CategoriesPage() {
  const { data = [], isLoading } = useGetCategoriesQuery()
  const [createCategory, createState] = useCreateCategoryMutation()
  const [updateCategory, updateState] = useUpdateCategoryMutation()
  const [deleteCategory, deleteState] = useDeleteCategoryMutation()
  const [restoreCategory, restoreState] = useRestoreCategoryMutation()
  const [open, setOpen] = useState(false)
  const [editing, setEditing] = useState<Category | null>(null)
  const [name, setName] = useState('')
  const [pendingDelete, setPendingDelete] = useState<Category | null>(null)
  const [restoreId, setRestoreId] = useState('')

  const columns = useMemo(
    () => [
      { key: 'id', header: 'ID', render: (row: Category) => row.id },
      { key: 'name', header: 'Name', render: (row: Category) => row.name },
      {
        key: 'actions',
        header: 'Actions',
        render: (row: Category) => (
          <div className="flex flex-wrap gap-2">
            <Button
              variant="secondary"
              onClick={() => {
                setEditing(row)
                setName(row.name)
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
        await updateCategory({ id: editing.id, body: { name } }).unwrap()
        toast.success('Category updated')
      } else {
        await createCategory({ name }).unwrap()
        toast.success('Category created')
      }
      setOpen(false)
      setEditing(null)
      setName('')
    } catch (error) {
      toast.error(getErrorMessage(error, 'Could not save category'))
    }
  }

  return (
    <div>
      <PageHeader
        title="Categories"
        subtitle="Business categories such as Supermart or Medical."
        actions={
          <Button
            onClick={() => {
              setEditing(null)
              setName('')
              setOpen(true)
            }}
          >
            Add category
          </Button>
        }
      />

      <DataTable
        columns={columns}
        rows={data}
        rowKey={(row) => row.id}
        loading={isLoading}
        emptyTitle="No categories"
        emptyDescription="Seeded categories usually appear on API startup. You can still add more here."
      />

      <div className="mt-4 flex flex-col gap-2 rounded-[var(--radius-card)] border border-dashed border-[var(--color-line)] bg-white/80 p-4 backdrop-blur-sm sm:flex-row sm:items-end">
        <div className="flex-1">
          <FieldLabel>Restore soft-deleted category by ID</FieldLabel>
          <TextInput value={restoreId} onChange={(e) => setRestoreId(e.target.value)} />
        </div>
        <Button
          variant="secondary"
          disabled={!restoreId || restoreState.isLoading}
          onClick={async () => {
            try {
              await restoreCategory(Number(restoreId)).unwrap()
              toast.success('Category restored')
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
        title={editing ? 'Edit category' : 'Add category'}
        onClose={() => setOpen(false)}
        footer={
          <>
            <Button variant="secondary" onClick={() => setOpen(false)} type="button">
              Cancel
            </Button>
            <Button form="category-form" disabled={createState.isLoading || updateState.isLoading}>
              Save
            </Button>
          </>
        }
      >
        <form id="category-form" onSubmit={onSubmit}>
          <FieldLabel>Name</FieldLabel>
          <TextInput value={name} onChange={(e) => setName(e.target.value)} required />
        </form>
      </Modal>

      <ConfirmDialog
        open={Boolean(pendingDelete)}
        title="Soft delete category"
        message={`Soft delete “${pendingDelete?.name}”?`}
        loading={deleteState.isLoading}
        onClose={() => setPendingDelete(null)}
        onConfirm={async () => {
          if (!pendingDelete) return
          try {
            await deleteCategory(pendingDelete.id).unwrap()
            toast.success('Category soft-deleted')
            setPendingDelete(null)
          } catch (error) {
            toast.error(getErrorMessage(error, 'Delete failed'))
          }
        }}
      />
    </div>
  )
}
