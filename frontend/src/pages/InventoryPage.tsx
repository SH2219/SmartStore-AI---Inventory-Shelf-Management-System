import { type FormEvent, useMemo, useState } from 'react'
import { toast } from 'react-toastify'
import {
  useCreateInventoryMutation,
  useDeleteInventoryMutation,
  useGetCompartmentsQuery,
  useGetInventoryByStoreQuery,
  useGetInventoryByStoreStatusQuery,
  useGetInventoryQuery,
  useGetProductsQuery,
  useGetStoresQuery,
  useUpdateInventoryMutation,
} from '../features/catalog/catalogApi'
import { Button } from '../components/ui/Button'
import { ConfirmDialog } from '../components/ui/ConfirmDialog'
import { DataTable } from '../components/ui/DataTable'
import { FieldLabel, SelectInput, TextInput } from '../components/ui/Field'
import { Modal } from '../components/ui/Modal'
import { PageHeader } from '../components/ui/PageHeader'
import { StatusBadge } from '../components/ui/StatusBadge'
import { getErrorMessage } from '../lib/errors'
import type { InventoryItem } from '../types/api'

const emptyForm = {
  store_id: '',
  product_id: '',
  compartment_id: '',
  quantity: '1',
  status: 'unallocated' as 'allocated' | 'unallocated',
}

export function InventoryPage() {
  const [storeFilter, setStoreFilter] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const allInventory = useGetInventoryQuery(undefined, {
    skip: Boolean(storeFilter),
  })
  const storeInventory = useGetInventoryByStoreQuery(Number(storeFilter), {
    skip: !storeFilter || Boolean(statusFilter),
  })
  const statusInventory = useGetInventoryByStoreStatusQuery(
    {
      storeId: Number(storeFilter),
      status: statusFilter as 'allocated' | 'unallocated',
    },
    { skip: !storeFilter || !statusFilter },
  )
  const data = storeFilter
    ? statusFilter
      ? (statusInventory.data ?? [])
      : (storeInventory.data ?? [])
    : (allInventory.data ?? [])
  const isLoading = storeFilter
    ? statusFilter
      ? statusInventory.isLoading
      : storeInventory.isLoading
    : allInventory.isLoading
  const { data: stores = [] } = useGetStoresQuery()
  const { data: products = [] } = useGetProductsQuery()
  const { data: compartments = [] } = useGetCompartmentsQuery()
  const [createInventory, createState] = useCreateInventoryMutation()
  const [updateInventory, updateState] = useUpdateInventoryMutation()
  const [deleteInventory, deleteState] = useDeleteInventoryMutation()
  const [open, setOpen] = useState(false)
  const [editing, setEditing] = useState<InventoryItem | null>(null)
  const [form, setForm] = useState(emptyForm)
  const [pendingDelete, setPendingDelete] = useState<InventoryItem | null>(null)

  const labels = useMemo(() => {
    const storeMap = new Map(stores.map((item) => [item.id, item.name]))
    const productMap = new Map(products.map((item) => [item.id, item.name]))
    const compartmentMap = new Map(compartments.map((item) => [item.id, item.name]))
    return {
      store: (id: number) => storeMap.get(id) || `#${id}`,
      product: (id: number) => productMap.get(id) || `#${id}`,
      compartment: (id?: number | null) =>
        id == null ? '—' : compartmentMap.get(id) || `#${id}`,
    }
  }, [stores, products, compartments])

  const filteredCompartments = compartments.filter(
    (item) => !form.store_id || item.store_id === Number(form.store_id),
  )

  const columns = useMemo(
    () => [
      { key: 'id', header: 'ID', render: (row: InventoryItem) => row.id },
      {
        key: 'store',
        header: 'Store',
        render: (row: InventoryItem) => labels.store(row.store_id),
      },
      {
        key: 'product',
        header: 'Product',
        render: (row: InventoryItem) => labels.product(row.product_id),
      },
      {
        key: 'compartment',
        header: 'Compartment',
        render: (row: InventoryItem) => labels.compartment(row.compartment_id),
      },
      { key: 'qty', header: 'Qty', render: (row: InventoryItem) => row.quantity },
      {
        key: 'status',
        header: 'Status',
        render: (row: InventoryItem) => (
          <StatusBadge
            label={row.status}
            tone={row.status === 'allocated' ? 'success' : 'warning'}
          />
        ),
      },
      {
        key: 'actions',
        header: 'Actions',
        render: (row: InventoryItem) => (
          <div className="flex flex-wrap gap-2">
            <Button
              variant="secondary"
              onClick={() => {
                setEditing(row)
                setForm({
                  store_id: String(row.store_id),
                  product_id: String(row.product_id),
                  compartment_id:
                    row.compartment_id != null ? String(row.compartment_id) : '',
                  quantity: String(row.quantity),
                  status: row.status,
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
    [labels],
  )

  async function onSubmit(event: FormEvent) {
    event.preventDefault()
    const body = {
      store_id: Number(form.store_id),
      product_id: Number(form.product_id),
      quantity: Number(form.quantity),
      status: form.status,
      compartment_id:
        form.status === 'allocated' && form.compartment_id
          ? Number(form.compartment_id)
          : null,
    }
    try {
      if (editing) {
        await updateInventory({ id: editing.id, body }).unwrap()
        toast.success('Inventory updated')
      } else {
        const existing = data.find(
          (row) =>
            row.store_id === body.store_id &&
            row.product_id === body.product_id &&
            row.status === body.status &&
            (row.compartment_id ?? null) === (body.compartment_id ?? null),
        )
        await createInventory(body).unwrap()
        toast.success(
          existing
            ? 'Matching inventory row found. Quantity was incremented.'
            : 'Inventory created',
        )
      }
      setOpen(false)
      setEditing(null)
      setForm(emptyForm)
    } catch (error) {
      toast.error(getErrorMessage(error, 'Could not save inventory'))
    }
  }

  return (
    <div>
      <PageHeader
        title="Inventory"
        subtitle="Track allocated shelf stock and unallocated receiving stock."
        actions={
          <Button
            onClick={() => {
              setEditing(null)
              setForm({
                ...emptyForm,
                store_id: stores[0] ? String(stores[0].id) : '',
                product_id: products[0] ? String(products[0].id) : '',
              })
              setOpen(true)
            }}
            >
              Add inventory
            </Button>
          }
        />

      <div className="mb-4 grid gap-3 sm:grid-cols-2">
        <div>
          <FieldLabel>Filter by store</FieldLabel>
          <SelectInput
            value={storeFilter}
            onChange={(e) => {
              setStoreFilter(e.target.value)
              if (!e.target.value) setStatusFilter('')
            }}
          >
            <option value="">All stores</option>
            {stores.map((store) => (
              <option key={store.id} value={store.id}>
                {store.name}
              </option>
            ))}
          </SelectInput>
        </div>
        <div>
          <FieldLabel>Filter by status</FieldLabel>
          <SelectInput
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            disabled={!storeFilter}
          >
            <option value="">All statuses</option>
            <option value="allocated">allocated</option>
            <option value="unallocated">unallocated</option>
          </SelectInput>
        </div>
      </div>

      {stores.length === 0 || products.length === 0 ? (
        <p className="mb-4 rounded-[var(--radius-card)] border border-dashed border-[var(--color-line)] bg-white/80 px-4 py-3 text-sm text-[var(--color-muted)]">
          {stores.length === 0
            ? 'No stores yet. Create a store before adding inventory.'
            : 'No products yet. Create a product before adding inventory.'}
        </p>
      ) : null}

      <DataTable
        columns={columns}
        rows={data}
        rowKey={(row) => row.id}
        loading={isLoading}
        emptyTitle="No inventory rows"
        emptyDescription="Create a store, product, and compartment first, then place stock here."
      />

      <Modal
        open={open}
        title={editing ? 'Edit inventory' : 'Add inventory'}
        onClose={() => setOpen(false)}
        footer={
          <>
            <Button variant="secondary" onClick={() => setOpen(false)} type="button">
              Cancel
            </Button>
            <Button
              form="inventory-form"
              disabled={createState.isLoading || updateState.isLoading}
            >
              Save
            </Button>
          </>
        }
      >
        <form id="inventory-form" className="space-y-4" onSubmit={onSubmit}>
          <div>
            <FieldLabel>Store</FieldLabel>
            <SelectInput
              value={form.store_id}
              onChange={(e) =>
                setForm((prev) => ({
                  ...prev,
                  store_id: e.target.value,
                  compartment_id: '',
                }))
              }
              required
            >
              <option value="">Select store</option>
              {stores.map((store) => (
                <option key={store.id} value={store.id}>
                  {store.name}
                </option>
              ))}
            </SelectInput>
            {stores.length === 0 ? (
              <p className="mt-1.5 text-xs text-[var(--color-muted)]">
                Create a store on the Stores page first.
              </p>
            ) : null}
          </div>
          <div>
            <FieldLabel>Product</FieldLabel>
            <SelectInput
              value={form.product_id}
              onChange={(e) => setForm((prev) => ({ ...prev, product_id: e.target.value }))}
              required
            >
              <option value="">Select product</option>
              {products.map((product) => (
                <option key={product.id} value={product.id}>
                  {product.name}
                </option>
              ))}
            </SelectInput>
          </div>
          <div>
            <FieldLabel>Quantity</FieldLabel>
            <TextInput
              type="number"
              min={0}
              value={form.quantity}
              onChange={(e) => setForm((prev) => ({ ...prev, quantity: e.target.value }))}
              required
            />
          </div>
          <div>
            <FieldLabel>Status</FieldLabel>
            <SelectInput
              value={form.status}
              onChange={(e) =>
                setForm((prev) => ({
                  ...prev,
                  status: e.target.value as 'allocated' | 'unallocated',
                  compartment_id:
                    e.target.value === 'unallocated' ? '' : prev.compartment_id,
                }))
              }
            >
              <option value="unallocated">unallocated</option>
              <option value="allocated">allocated</option>
            </SelectInput>
          </div>
          {form.status === 'allocated' ? (
            <div>
              <FieldLabel>Compartment</FieldLabel>
              <SelectInput
                value={form.compartment_id}
                onChange={(e) =>
                  setForm((prev) => ({ ...prev, compartment_id: e.target.value }))
                }
                required
              >
                <option value="">Select compartment</option>
                {filteredCompartments.map((item) => (
                  <option key={item.id} value={item.id}>
                    {item.name}
                  </option>
                ))}
              </SelectInput>
            </div>
          ) : null}
        </form>
      </Modal>

      <ConfirmDialog
        open={Boolean(pendingDelete)}
        title="Delete inventory"
        message={`Delete inventory row #${pendingDelete?.id}?`}
        loading={deleteState.isLoading}
        onClose={() => setPendingDelete(null)}
        onConfirm={async () => {
          if (!pendingDelete) return
          try {
            await deleteInventory(pendingDelete.id).unwrap()
            toast.success('Inventory deleted')
            setPendingDelete(null)
          } catch (error) {
            toast.error(getErrorMessage(error, 'Delete failed'))
          }
        }}
      />
    </div>
  )
}
