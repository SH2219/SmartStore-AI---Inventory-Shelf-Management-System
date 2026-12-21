import type {
  Compartment,
  InventoryItem,
  Product,
  ProductType,
  Store,
} from '../types/api'

export function sumQuantity(items: InventoryItem[]) {
  return items.reduce((total, item) => total + item.quantity, 0)
}

export function statusQuantityBreakdown(inventory: InventoryItem[]) {
  const allocated = sumQuantity(inventory.filter((item) => item.status === 'allocated'))
  const unallocated = sumQuantity(inventory.filter((item) => item.status === 'unallocated'))
  return [
    { name: 'Allocated', value: allocated, fill: '#1f6b4a' },
    { name: 'Unallocated', value: unallocated, fill: '#b08d57' },
  ]
}

export function stockByStore(inventory: InventoryItem[], stores: Store[]) {
  const storeNames = new Map(stores.map((store) => [store.id, store.name]))
  const totals = new Map<number, { allocated: number; unallocated: number }>()

  for (const item of inventory) {
    const current = totals.get(item.store_id) ?? { allocated: 0, unallocated: 0 }
    if (item.status === 'allocated') current.allocated += item.quantity
    else current.unallocated += item.quantity
    totals.set(item.store_id, current)
  }

  return [...totals.entries()]
    .map(([storeId, values]) => ({
      store: storeNames.get(storeId) ?? `Store #${storeId}`,
      allocated: values.allocated,
      unallocated: values.unallocated,
      total: values.allocated + values.unallocated,
    }))
    .sort((a, b) => b.total - a.total)
}

export function topProductsByQuantity(
  inventory: InventoryItem[],
  products: Product[],
  limit = 6,
) {
  const productNames = new Map(products.map((product) => [product.id, product.name]))
  const totals = new Map<number, number>()

  for (const item of inventory) {
    totals.set(item.product_id, (totals.get(item.product_id) ?? 0) + item.quantity)
  }

  return [...totals.entries()]
    .map(([productId, quantity]) => ({
      name: productNames.get(productId) ?? `Product #${productId}`,
      quantity,
    }))
    .sort((a, b) => b.quantity - a.quantity)
    .slice(0, limit)
}

export function productsByType(products: Product[], productTypes: ProductType[]) {
  const typeNames = new Map(productTypes.map((type) => [type.id, type.name]))
  const counts = new Map<number, number>()

  for (const product of products) {
    counts.set(product.product_type_id, (counts.get(product.product_type_id) ?? 0) + 1)
  }

  return [...counts.entries()]
    .map(([typeId, count]) => ({
      name: typeNames.get(typeId) ?? `Type #${typeId}`,
      count,
    }))
    .sort((a, b) => b.count - a.count)
}

export function compartmentUtilization(
  inventory: InventoryItem[],
  compartments: Compartment[],
  limit = 8,
) {
  const stockByCompartment = new Map<number, number>()

  for (const item of inventory) {
    if (item.status !== 'allocated' || item.compartment_id == null) continue
    stockByCompartment.set(
      item.compartment_id,
      (stockByCompartment.get(item.compartment_id) ?? 0) + item.quantity,
    )
  }

  return compartments
    .map((compartment) => {
      const stock = stockByCompartment.get(compartment.id) ?? 0
      const capacity = compartment.capacity ?? 0
      const utilization =
        capacity > 0 ? Math.min(100, Math.round((stock / capacity) * 100)) : stock > 0 ? 100 : 0
      return {
        name: compartment.name,
        stock,
        capacity,
        utilization,
      }
    })
    .sort((a, b) => b.utilization - a.utilization || b.stock - a.stock)
    .slice(0, limit)
}

export function compartmentsByStore(compartments: Compartment[], stores: Store[]) {
  const storeNames = new Map(stores.map((store) => [store.id, store.name]))
  const counts = new Map<number, number>()

  for (const compartment of compartments) {
    counts.set(compartment.store_id, (counts.get(compartment.store_id) ?? 0) + 1)
  }

  return [...counts.entries()]
    .map(([storeId, count]) => ({
      store: storeNames.get(storeId) ?? `Store #${storeId}`,
      count,
    }))
    .sort((a, b) => b.count - a.count)
}
