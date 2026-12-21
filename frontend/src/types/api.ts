export type User = {
  id: number
  email: string
  full_name: string
  role: string
  is_active: boolean
}

export type TokenPair = {
  access_token: string
  refresh_token: string
  token_type: string
}

export type Store = {
  id: number
  name: string
  location?: string | null
}

export type Category = {
  id: number
  name: string
}

export type ProductType = {
  id: number
  name: string
}

export type Product = {
  id: number
  name: string
  barcode: string
  unit: string
  product_type_id: number
}

export type ProductSearchResult = Product & {
  product_type_name: string
  total_inventory: number
  allocated_inventory: number
  unallocated_inventory: number
}

export type Vendor = {
  id: number
  name: string
  contact?: string | null
}

export type Compartment = {
  id: number
  name: string
  capacity?: number | null
  store_id: number
}

export type InventoryItem = {
  id: number
  store_id: number
  product_id: number
  compartment_id?: number | null
  quantity: number
  status: 'allocated' | 'unallocated'
}

export type Purchase = {
  id: number
  store_id: number
  vendor_id: number
  created_at: string
}

export type PurchaseItem = {
  id: number
  purchase_id: number
  product_id: number
  quantity: number
  cost_price: number
}

export type Bill = {
  id: number
  store_id: number
  created_at: string
}

export type BillItem = {
  id: number
  bill_id: number
  product_id: number
  quantity: number
  price: number
}

export type ProductSuggestion = {
  id: number
  name: string
  barcode?: string | null
  suggested_by?: string | null
}

export type CategorySuggestion = {
  id: number
  name: string
  suggested_by?: string | null
}

export type AIAskResponse = {
  answer: string
  store_id: number
  store_name: string
  used_llm: boolean
  retrieval_strategy: string
  context_chunks: Array<{
    chunk_id: string
    source_type: string
    title: string
    content: string
    score: number
    source?: string | null
    scope?: string | null
  }>
  suggestions: string[]
}
