import { type FormEvent, useMemo, useState } from 'react'
import { toast } from 'react-toastify'
import {
  useCreateProductTypeMutation,
  useDeleteProductTypeMutation,
  useGetCategoriesQuery,
  useGetProductTypesByCategoryQuery,
  useGetProductTypesQuery,
  useRestoreProductTypeMutation,
  useUpdateProductTypeMutation,
} from '../features/catalog/catalogApi'
import { Button } from '../components/ui/Button'
import { ConfirmDialog } from '../components/ui/ConfirmDialog'
import { DataTable } from '../components/ui/DataTable'
import { FieldLabel, SelectInput, TextInput } from '../components/ui/Field'
import { Modal } from '../components/ui/Modal'
import { PageHeader } from '../components/ui/PageHeader'
import { getErrorMessage } from '../lib/errors'
import type { ProductType } from '../types/api'

export function ProductTypesPage() {
  const [categoryId, setCategoryId] = useState('')
  const { data: categories = [] } = useGetCategoriesQuery()
  const allTypes = useGetProductTypesQuery(undefined, { skip: Boolean(categoryId) })
  const categoryTypes = useGetProductTypesByCategoryQuery(Number(categoryId), {
    skip: !categoryId,
  })
  const data = categoryId ? (categoryTypes.data ?? []) : (allTypes.data ?? [])
  const isLoading = categoryId ? categoryTypes.isLoading : allTypes.isLoading

  const [createProductType, createState] = useCreateProductTypeMutation()
  const [updateProductType, updateState] = useUpdateProductTypeMutation()
  const [deleteProductType, deleteState] = useDeleteProductTypeMutation()
  const [restoreProductType, restoreState] = useRestoreProductTypeMutation()
  const [open, setOpen] = useState(false)
  const [editing, setEditing] = useState<ProductType | null>(null)
  const [name, setName] = useState('')
  const [pendingDelete, setPendingDelete] = useState<ProductType | null>(null)
  const [restoreId, setRestoreId] = useState('')

  const columns = useMemo(
    () => [
      { key: 'id', header: 'ID', render: (row: ProductType) => row.id },
      { key: 'name', header: 'Product type', render: (row: ProductType) => row.name },
      {
        key: 'actions',
        header: 'Actions',
        render: (row: ProductType) => (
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
        await updateProductType({ id: editing.id, body: { name } }).unwrap()
        toast.success('Product type updated')
      } else {
        await createProductType({ name }).unwrap()
        toast.success('Product type created')
      }
      setOpen(false)
      setEditing(null)
      setName('')
    } catch (error) {
      toast.error(getErrorMessage(error, 'Could not save product type'))
    }
  }

  return (
    <div>
      <PageHeader
        title="Product types"
        subtitle="Generic types such as Milk or Tablet. Filter by category to follow the backend mapping."
        actions={
          <Button
            onClick={() => {
              setEditing(null)
              setName('')
              setOpen(true)
            }}
          >
            Add product type
          </Button>
        }
      />

      <div className="mb-4 max-w-sm">
        <FieldLabel>Filter by category</FieldLabel>
        <SelectInput value={categoryId} onChange={(e) => setCategoryId(e.target.value)}>
          <option value="">All product types</option>
          {categories.map((category) => (
            <option key={category.id} value={category.id}>
              {category.name}
            </option>
          ))}
        </SelectInput>
      </div>

      <DataTable
        columns={columns}
        rows={data}
        rowKey={(row) => row.id}
        loading={isLoading}
        emptyTitle="No product types"
        emptyDescription="Seeded types appear on API startup. Filter by category or add a new type."
      />

      <div className="mt-4 flex flex-col gap-2 rounded-[var(--radius-card)] border border-dashed border-[var(--color-line)] bg-white/80 p-4 backdrop-blur-sm sm:flex-row sm:items-end">
        <div className="flex-1">
          <FieldLabel>Restore soft-deleted product type by ID</FieldLabel>
          <TextInput value={restoreId} onChange={(e) => setRestoreId(e.target.value)} />
        </div>
        <Button
          variant="secondary"
          disabled={!restoreId || restoreState.isLoading}
          onClick={async () => {
            try {
              await restoreProductType(Number(restoreId)).unwrap()
              toast.success('Product type restored')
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
        title={editing ? 'Edit product type' : 'Add product type'}
        onClose={() => setOpen(false)}
        footer={
          <>
            <Button variant="secondary" onClick={() => setOpen(false)} type="button">
              Cancel
            </Button>
            <Button
              form="product-type-form"
              disabled={createState.isLoading || updateState.isLoading}
            >
              Save
            </Button>
          </>
        }
      >
        <form id="product-type-form" onSubmit={onSubmit}>
          <FieldLabel>Name</FieldLabel>
          <TextInput value={name} onChange={(e) => setName(e.target.value)} required />
        </form>
      </Modal>

      <ConfirmDialog
        open={Boolean(pendingDelete)}
        title="Soft delete product type"
        message={`Soft delete “${pendingDelete?.name}”?`}
        loading={deleteState.isLoading}
        onClose={() => setPendingDelete(null)}
        onConfirm={async () => {
          if (!pendingDelete) return
          try {
            await deleteProductType(pendingDelete.id).unwrap()
            toast.success('Product type soft-deleted')
            setPendingDelete(null)
          } catch (error) {
            toast.error(getErrorMessage(error, 'Delete failed'))
          }
        }}
      />
    </div>
  )
}
