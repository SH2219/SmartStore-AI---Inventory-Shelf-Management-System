import { type FormEvent, useMemo, useState } from 'react'
import { toast } from 'react-toastify'
import {
  useCreatePurchaseItemMutation,
  useCreatePurchaseMutation,
  useGetProductsQuery,
  useGetPurchaseItemsQuery,
  useGetPurchasesQuery,
  useGetStoresQuery,
  useGetVendorsQuery,
} from '../features/catalog/catalogApi'
import { Button } from '../components/ui/Button'
import { DataTable } from '../components/ui/DataTable'
import { FieldLabel, SelectInput, TextInput } from '../components/ui/Field'
import { Modal } from '../components/ui/Modal'
import { PageHeader } from '../components/ui/PageHeader'
import { getErrorMessage } from '../lib/errors'
import type { Purchase } from '../types/api'

export function PurchasesPage() {
  const { data = [], isLoading } = useGetPurchasesQuery()
  const { data: stores = [] } = useGetStoresQuery()
  const { data: vendors = [] } = useGetVendorsQuery()
  const { data: products = [] } = useGetProductsQuery()
  const [createPurchase, createState] = useCreatePurchaseMutation()
  const [createPurchaseItem, itemState] = useCreatePurchaseItemMutation()
  const [open, setOpen] = useState(false)
  const [selected, setSelected] = useState<Purchase | null>(null)
  const [form, setForm] = useState({ store_id: '', vendor_id: '' })
  const [itemForm, setItemForm] = useState({ product_id: '', quantity: '1', cost_price: '0' })
  const { data: items = [], isLoading: itemsLoading } = useGetPurchaseItemsQuery(
    selected?.id ?? 0,
    { skip: !selected },
  )

  const storeName = useMemo(() => {
    const map = new Map(stores.map((item) => [item.id, item.name]))
    return (id: number) => map.get(id) || `Store #${id}`
  }, [stores])
  const vendorName = useMemo(() => {
    const map = new Map(vendors.map((item) => [item.id, item.name]))
    return (id: number) => map.get(id) || `Vendor #${id}`
  }, [vendors])
  const productName = useMemo(() => {
    const map = new Map(products.map((item) => [item.id, item.name]))
    return (id: number) => map.get(id) || `Product #${id}`
  }, [products])

  const columns = useMemo(
    () => [
      { key: 'id', header: 'ID', render: (row: Purchase) => row.id },
      { key: 'store', header: 'Store', render: (row: Purchase) => storeName(row.store_id) },
      {
        key: 'vendor',
        header: 'Vendor',
        render: (row: Purchase) => vendorName(row.vendor_id),
      },
      {
        key: 'created',
        header: 'Created',
        render: (row: Purchase) => new Date(row.created_at).toLocaleString(),
      },
      {
        key: 'actions',
        header: 'Actions',
        render: (row: Purchase) => (
          <Button variant="secondary" onClick={() => setSelected(row)}>
            Items
          </Button>
        ),
      },
    ],
    [storeName, vendorName],
  )

  async function onCreate(event: FormEvent) {
    event.preventDefault()
    try {
      const purchase = await createPurchase({
        store_id: Number(form.store_id),
        vendor_id: Number(form.vendor_id),
      }).unwrap()
      toast.success('Purchase created')
      setOpen(false)
      setSelected(purchase)
    } catch (error) {
      toast.error(getErrorMessage(error, 'Could not create purchase'))
    }
  }

  async function onAddItem(event: FormEvent) {
    event.preventDefault()
    if (!selected) return
    try {
      await createPurchaseItem({
        purchase_id: selected.id,
        product_id: Number(itemForm.product_id),
        quantity: Number(itemForm.quantity),
        cost_price: Number(itemForm.cost_price),
      }).unwrap()
      toast.success('Purchase item added')
      setItemForm({ product_id: '', quantity: '1', cost_price: '0' })
    } catch (error) {
      toast.error(getErrorMessage(error, 'Could not add purchase item'))
    }
  }

  return (
    <div>
      <PageHeader
        title="Purchases"
        subtitle="Record incoming stock from vendors. Purchases do not auto-update inventory on the backend."
        actions={
          <Button
            onClick={() => {
              setForm({
                store_id: stores[0] ? String(stores[0].id) : '',
                vendor_id: vendors[0] ? String(vendors[0].id) : '',
              })
              setOpen(true)
            }}
          >
            Add purchase
          </Button>
        }
      />

      <DataTable
        columns={columns}
        rows={data}
        rowKey={(row) => row.id}
        loading={isLoading}
        emptyTitle="No purchases"
        emptyDescription="Create a store and vendor first, then record a purchase."
      />

      <Modal
        open={open}
        title="Add purchase"
        onClose={() => setOpen(false)}
        footer={
          <>
            <Button variant="secondary" onClick={() => setOpen(false)} type="button">
              Cancel
            </Button>
            <Button form="purchase-form" disabled={createState.isLoading}>
              Save
            </Button>
          </>
        }
      >
        <form id="purchase-form" className="space-y-4" onSubmit={onCreate}>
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
            <FieldLabel>Vendor</FieldLabel>
            <SelectInput
              value={form.vendor_id}
              onChange={(e) => setForm((prev) => ({ ...prev, vendor_id: e.target.value }))}
              required
            >
              <option value="">Select vendor</option>
              {vendors.map((vendor) => (
                <option key={vendor.id} value={vendor.id}>
                  {vendor.name}
                </option>
              ))}
            </SelectInput>
          </div>
        </form>
      </Modal>

      <Modal
        open={Boolean(selected)}
        title={selected ? `Purchase #${selected.id} items` : 'Purchase items'}
        onClose={() => setSelected(null)}
      >
        <div className="space-y-4">
          {itemsLoading ? (
            <p className="text-sm text-[var(--color-muted)]">Loading items…</p>
          ) : items.length === 0 ? (
            <p className="text-sm text-[var(--color-muted)]">No items on this purchase yet.</p>
          ) : (
            <ul className="space-y-2 text-sm">
              {items.map((item) => (
                <li
                  key={item.id}
                  className="rounded-[var(--radius-control)] bg-[#f5f6f8] px-3 py-2"
                >
                  {productName(item.product_id)} · qty {item.quantity} · cost {item.cost_price}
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
                <FieldLabel>Cost price</FieldLabel>
                <TextInput
                  type="number"
                  min={0}
                  value={itemForm.cost_price}
                  onChange={(e) =>
                    setItemForm((prev) => ({ ...prev, cost_price: e.target.value }))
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
