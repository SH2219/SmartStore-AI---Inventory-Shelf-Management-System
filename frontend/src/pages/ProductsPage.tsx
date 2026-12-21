import { type FormEvent, useMemo, useState } from 'react'
import { toast } from 'react-toastify'
import {
  useCreateProductMutation,
  useDeleteProductMutation,
  useGetCategoriesQuery,
  useGetProductTypesByCategoryQuery,
  useGetProductTypesQuery,
  useGetProductsQuery,
  useGetStoresQuery,
  useRestoreProductMutation,
  useSearchProductsQuery,
  useUpdateProductMutation,
} from '../features/catalog/catalogApi'
import { Button } from '../components/ui/Button'
import { ConfirmDialog } from '../components/ui/ConfirmDialog'
import { DataTable } from '../components/ui/DataTable'
import { FieldLabel, SelectInput, TextInput } from '../components/ui/Field'
import { Modal } from '../components/ui/Modal'
import { PageHeader } from '../components/ui/PageHeader'
import { getErrorMessage } from '../lib/errors'
import type { Product } from '../types/api'

const emptyForm = {
  name: '',
  barcode: '',
  unit: 'piece',
  category_id: '',
  product_type_id: '',
}

export function ProductsPage() {
  const { data = [], isLoading } = useGetProductsQuery()
  const { data: productTypes = [] } = useGetProductTypesQuery()
  const { data: categories = [] } = useGetCategoriesQuery()
  const { data: stores = [] } = useGetStoresQuery()
  const [createProduct, createState] = useCreateProductMutation()
  const [updateProduct, updateState] = useUpdateProductMutation()
  const [deleteProduct, deleteState] = useDeleteProductMutation()
  const [restoreProduct, restoreState] = useRestoreProductMutation()
  const [open, setOpen] = useState(false)
  const [editing, setEditing] = useState<Product | null>(null)
  const [form, setForm] = useState(emptyForm)
  const [pendingDelete, setPendingDelete] = useState<Product | null>(null)
  const [restoreId, setRestoreId] = useState('')
  const [search, setSearch] = useState('')
  const [searchStoreId, setSearchStoreId] = useState('')
  const searchEnabled = search.trim().length > 0
  const { data: searchResults = [], isFetching: searching } = useSearchProductsQuery(
    {
      q: search.trim(),
      store_id: searchStoreId ? Number(searchStoreId) : undefined,
    },
    { skip: !searchEnabled },
  )
  const { data: categoryTypes = [] } = useGetProductTypesByCategoryQuery(
    Number(form.category_id),
    { skip: !form.category_id },
  )

  const typeName = useMemo(() => {
    const map = new Map(productTypes.map((item) => [item.id, item.name]))
    return (id: number) => map.get(id) || `Type #${id}`
  }, [productTypes])

  const selectableTypes = editing || !form.category_id ? productTypes : categoryTypes

  const columns = useMemo(
    () => [
      { key: 'id', header: 'ID', render: (row: Product) => row.id },
      { key: 'name', header: 'Product', render: (row: Product) => row.name },
      { key: 'barcode', header: 'Barcode', render: (row: Product) => row.barcode },
      { key: 'unit', header: 'Unit', render: (row: Product) => row.unit },
      {
        key: 'type',
        header: 'Type',
        render: (row: Product) => typeName(row.product_type_id),
      },
      {
        key: 'actions',
        header: 'Actions',
        render: (row: Product) => (
          <div className="flex flex-wrap gap-2">
            <Button
              variant="secondary"
              onClick={() => {
                setEditing(row)
                setForm({
                  name: row.name,
                  barcode: row.barcode,
                  unit: row.unit,
                  category_id: '',
                  product_type_id: String(row.product_type_id),
                })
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
    [typeName],
  )

  async function onSubmit(event: FormEvent) {
    event.preventDefault()
    const body = {
      name: form.name,
      barcode: form.barcode,
      unit: form.unit,
      product_type_id: Number(form.product_type_id),
    }
    try {
      if (editing) {
        await updateProduct({ id: editing.id, body }).unwrap()
        toast.success('Product updated')
      } else {
        await createProduct(body).unwrap()
        toast.success('Product created')
      }
      setOpen(false)
      setEditing(null)
      setForm(emptyForm)
    } catch (error) {
      toast.error(getErrorMessage(error, 'Could not save product'))
    }
  }

  return (
    <div>
      <PageHeader
        title="Products"
        subtitle="Create sellable items after choosing a category and its mapped product type."
        actions={
          <Button
            onClick={() => {
              setEditing(null)
              setForm({
                ...emptyForm,
                category_id: categories[0] ? String(categories[0].id) : '',
              })
              setOpen(true)
            }}
          >
            Add product
          </Button>
        }
      />

      <div className="mb-4 grid gap-3 sm:grid-cols-[1fr_180px]">
        <div>
          <FieldLabel>Search products</FieldLabel>
          <TextInput
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search by name or barcode"
          />
        </div>
        <div>
          <FieldLabel>Store stock filter</FieldLabel>
          <SelectInput
            value={searchStoreId}
            onChange={(e) => setSearchStoreId(e.target.value)}
          >
            <option value="">All stores</option>
            {stores.map((store) => (
              <option key={store.id} value={store.id}>
                {store.name}
              </option>
            ))}
          </SelectInput>
        </div>
      </div>

      {searchEnabled ? (
        <div className="mb-4">
          <DataTable
            columns={[
              { key: 'name', header: 'Product', render: (row) => row.name },
              { key: 'type', header: 'Type', render: (row) => row.product_type_name },
              { key: 'total', header: 'Total', render: (row) => row.total_inventory },
              {
                key: 'allocated',
                header: 'Allocated',
                render: (row) => row.allocated_inventory,
              },
              {
                key: 'unallocated',
                header: 'Unallocated',
                render: (row) => row.unallocated_inventory,
              },
            ]}
            rows={searchResults}
            rowKey={(row) => row.id}
            loading={searching}
            emptyTitle="No search matches"
            emptyDescription="Try another keyword or clear search to see the full catalog."
          />
        </div>
      ) : null}

      <DataTable
        columns={columns}
        rows={data}
        rowKey={(row) => row.id}
        loading={isLoading}
        emptyTitle="No products"
        emptyDescription="Choose a category, then a mapped product type, then create the product."
      />

      <div className="mt-4 flex flex-col gap-2 rounded-[var(--radius-card)] border border-dashed border-[var(--color-line)] bg-white/80 p-4 backdrop-blur-sm sm:flex-row sm:items-end">
        <div className="flex-1">
          <FieldLabel>Restore soft-deleted product by ID</FieldLabel>
          <TextInput value={restoreId} onChange={(e) => setRestoreId(e.target.value)} />
        </div>
        <Button
          variant="secondary"
          disabled={!restoreId || restoreState.isLoading}
          onClick={async () => {
            try {
              await restoreProduct(Number(restoreId)).unwrap()
              toast.success('Product restored')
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
        title={editing ? 'Edit product' : 'Add product'}
        onClose={() => setOpen(false)}
        footer={
          <>
            <Button variant="secondary" onClick={() => setOpen(false)} type="button">
              Cancel
            </Button>
            <Button form="product-form" disabled={createState.isLoading || updateState.isLoading}>
              Save
            </Button>
          </>
        }
      >
        <form id="product-form" className="space-y-4" onSubmit={onSubmit}>
          <div>
            <FieldLabel>Name</FieldLabel>
            <TextInput
              value={form.name}
              onChange={(e) => setForm((prev) => ({ ...prev, name: e.target.value }))}
              required
            />
          </div>
          <div>
            <FieldLabel>Barcode</FieldLabel>
            <TextInput
              value={form.barcode}
              onChange={(e) => setForm((prev) => ({ ...prev, barcode: e.target.value }))}
              required
            />
          </div>
          <div>
            <FieldLabel>Unit</FieldLabel>
            <TextInput
              value={form.unit}
              onChange={(e) => setForm((prev) => ({ ...prev, unit: e.target.value }))}
              required
            />
          </div>
          {!editing ? (
            <div>
              <FieldLabel>Category</FieldLabel>
              <SelectInput
                value={form.category_id}
                onChange={(e) =>
                  setForm((prev) => ({
                    ...prev,
                    category_id: e.target.value,
                    product_type_id: '',
                  }))
                }
                required
              >
                <option value="">Select category</option>
                {categories.map((category) => (
                  <option key={category.id} value={category.id}>
                    {category.name}
                  </option>
                ))}
              </SelectInput>
            </div>
          ) : null}
          <div>
            <FieldLabel>Product type</FieldLabel>
            <SelectInput
              value={form.product_type_id}
              onChange={(e) =>
                setForm((prev) => ({ ...prev, product_type_id: e.target.value }))
              }
              required
            >
              <option value="">Select type</option>
              {selectableTypes.map((item) => (
                <option key={item.id} value={item.id}>
                  {item.name}
                </option>
              ))}
            </SelectInput>
          </div>
        </form>
      </Modal>

      <ConfirmDialog
        open={Boolean(pendingDelete)}
        title="Soft delete product"
        message={`Soft delete “${pendingDelete?.name}”?`}
        loading={deleteState.isLoading}
        onClose={() => setPendingDelete(null)}
        onConfirm={async () => {
          if (!pendingDelete) return
          try {
            await deleteProduct(pendingDelete.id).unwrap()
            toast.success('Product soft-deleted')
            setPendingDelete(null)
          } catch (error) {
            toast.error(getErrorMessage(error, 'Delete failed'))
          }
        }}
      />
    </div>
  )
}
