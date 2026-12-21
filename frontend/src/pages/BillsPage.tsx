import { type FormEvent, useMemo, useState } from 'react'
import { toast } from 'react-toastify'
import {
  useCreateBillItemMutation,
  useCreateBillMutation,
  useGetBillItemsQuery,
  useGetBillsByStoreQuery,
  useGetBillsQuery,
  useGetProductsQuery,
  useGetStoresQuery,
} from '../features/catalog/catalogApi'
import { Button } from '../components/ui/Button'
import { DataTable } from '../components/ui/DataTable'
import { FieldLabel, SelectInput, TextInput } from '../components/ui/Field'
import { Modal } from '../components/ui/Modal'
import { PageHeader } from '../components/ui/PageHeader'
import { getErrorMessage } from '../lib/errors'
import type { Bill } from '../types/api'

export function BillsPage() {
  const [storeFilter, setStoreFilter] = useState('')
  const allBills = useGetBillsQuery(undefined, { skip: Boolean(storeFilter) })
  const storeBills = useGetBillsByStoreQuery(Number(storeFilter), { skip: !storeFilter })
  const data = storeFilter ? (storeBills.data ?? []) : (allBills.data ?? [])
  const isLoading = storeFilter ? storeBills.isLoading : allBills.isLoading

  const { data: stores = [] } = useGetStoresQuery()
  const { data: products = [] } = useGetProductsQuery()
  const [createBill, createState] = useCreateBillMutation()
  const [createBillItem, itemState] = useCreateBillItemMutation()
  const [open, setOpen] = useState(false)
  const [selected, setSelected] = useState<Bill | null>(null)
  const [storeId, setStoreId] = useState('')
  const [itemForm, setItemForm] = useState({ product_id: '', quantity: '1', price: '0' })
  const { data: items = [], isLoading: itemsLoading } = useGetBillItemsQuery(
    selected?.id ?? 0,
    { skip: !selected },
  )

  const storeName = useMemo(() => {
    const map = new Map(stores.map((item) => [item.id, item.name]))
    return (id: number) => map.get(id) || `Store #${id}`
  }, [stores])
  const productName = useMemo(() => {
    const map = new Map(products.map((item) => [item.id, item.name]))
    return (id: number) => map.get(id) || `Product #${id}`
  }, [products])

  const columns = useMemo(
    () => [
      { key: 'id', header: 'ID', render: (row: Bill) => row.id },
      { key: 'store', header: 'Store', render: (row: Bill) => storeName(row.store_id) },
      {
        key: 'created',
        header: 'Created',
        render: (row: Bill) => new Date(row.created_at).toLocaleString(),
      },
      {
        key: 'actions',
        header: 'Actions',
        render: (row: Bill) => (
          <Button variant="secondary" onClick={() => setSelected(row)}>
            Items
          </Button>
        ),
      },
    ],
    [storeName],
  )

  async function onCreate(event: FormEvent) {
    event.preventDefault()
    try {
      const bill = await createBill({ store_id: Number(storeId) }).unwrap()
      toast.success('Bill created')
      setOpen(false)
      setSelected(bill)
    } catch (error) {
      toast.error(getErrorMessage(error, 'Could not create bill'))
    }
  }

  async function onAddItem(event: FormEvent) {
    event.preventDefault()
    if (!selected) return
    try {
      await createBillItem({
        bill_id: selected.id,
        product_id: Number(itemForm.product_id),
        quantity: Number(itemForm.quantity),
        price: Number(itemForm.price),
      }).unwrap()
      toast.success('Bill item added')
      setItemForm({ product_id: '', quantity: '1', price: '0' })
    } catch (error) {
      toast.error(getErrorMessage(error, 'Could not add bill item'))
    }
  }

  return (
    <div>
      <PageHeader
        title="Bills"
        subtitle="Record sales. Filter by store using the backend store bills endpoint."
        actions={
          <Button
            onClick={() => {
              setStoreId(stores[0] ? String(stores[0].id) : '')
              setOpen(true)
            }}
          >
            Add bill
          </Button>
        }
      />

      <div className="mb-4 max-w-sm">
        <FieldLabel>Filter by store</FieldLabel>
        <SelectInput value={storeFilter} onChange={(e) => setStoreFilter(e.target.value)}>
          <option value="">All bills</option>
          {stores.map((store) => (
            <option key={store.id} value={store.id}>
              {store.name}
            </option>
          ))}
        </SelectInput>
      </div>

      <DataTable
        columns={columns}
        rows={data}
        rowKey={(row) => row.id}
        loading={isLoading}
        emptyTitle="No bills"
        emptyDescription="Create a store first, then record a sale bill."
      />

      <Modal
        open={open}
        title="Add bill"
        onClose={() => setOpen(false)}
        footer={
          <>
            <Button variant="secondary" onClick={() => setOpen(false)} type="button">
              Cancel
            </Button>
            <Button form="bill-form" disabled={createState.isLoading}>
              Save
            </Button>
          </>
        }
      >
        <form id="bill-form" onSubmit={onCreate}>
          <FieldLabel>Store</FieldLabel>
          <SelectInput value={storeId} onChange={(e) => setStoreId(e.target.value)} required>
            <option value="">Select store</option>
            {stores.map((store) => (
              <option key={store.id} value={store.id}>
                {store.name}
              </option>
            ))}
          </SelectInput>
        </form>
      </Modal>

      <Modal
        open={Boolean(selected)}
        title={selected ? `Bill #${selected.id} items` : 'Bill items'}
        onClose={() => setSelected(null)}
      >
        <div className="space-y-4">
          {itemsLoading ? (
            <p className="text-sm text-[var(--color-muted)]">Loading items…</p>
          ) : items.length === 0 ? (
            <p className="text-sm text-[var(--color-muted)]">No items on this bill yet.</p>
          ) : (
            <ul className="space-y-2 text-sm">
              {items.map((item) => (
                <li
                  key={item.id}
                  className="rounded-[var(--radius-control)] bg-[#f5f6f8] px-3 py-2"
                >
                  {productName(item.product_id)} · qty {item.quantity} · price {item.price}
                </li>
              ))}
            </ul>
          )}

          <form className="space-y-3" onSubmit={onAddItem}>
            <div>
              <FieldLabel>Product</FieldLabel>
              <SelectInput
                value={itemForm.product_id}
                onChange={(e) =>
                  setItemForm((prev) => ({ ...prev, product_id: e.target.value }))
                }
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
            <div className="grid gap-3 sm:grid-cols-2">
              <div>
                <FieldLabel>Quantity</FieldLabel>
                <TextInput
                  type="number"
                  min={1}
                  value={itemForm.quantity}
                  onChange={(e) =>
                    setItemForm((prev) => ({ ...prev, quantity: e.target.value }))
                  }
                  required
                />
              </div>
              <div>
                <FieldLabel>Price</FieldLabel>
                <TextInput
                  type="number"
                  min={0}
                  value={itemForm.price}
                  onChange={(e) =>
                    setItemForm((prev) => ({ ...prev, price: e.target.value }))
                  }
                  required
                />
              </div>
            </div>
            <Button className="w-full" disabled={itemState.isLoading}>
              Add item
            </Button>
          </form>
        </div>
      </Modal>
    </div>
  )
}
