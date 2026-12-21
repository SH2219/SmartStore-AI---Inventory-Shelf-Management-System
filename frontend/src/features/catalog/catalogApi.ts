import { baseApi } from '../../services/baseApi'
import type {
  Bill,
  BillItem,
  Category,
  CategorySuggestion,
  Compartment,
  InventoryItem,
  Product,
  ProductSearchResult,
  ProductSuggestion,
  ProductType,
  Purchase,
  PurchaseItem,
  Store,
  Vendor,
} from '../../types/api'

export const catalogApi = baseApi.injectEndpoints({
  endpoints: (builder) => ({
    getStores: builder.query<Store[], void>({
      query: () => '/stores/',
      providesTags: ['Stores'],
    }),
    createStore: builder.mutation<Store, Partial<Store>>({
      query: (body) => ({ url: '/stores/', method: 'POST', body }),
      invalidatesTags: ['Stores'],
    }),
    updateStore: builder.mutation<Store, { id: number; body: Partial<Store> }>({
      query: ({ id, body }) => ({ url: `/stores/${id}`, method: 'PUT', body }),
      invalidatesTags: ['Stores'],
    }),
    deleteStore: builder.mutation<void, number>({
      query: (id) => ({ url: `/stores/${id}`, method: 'DELETE' }),
      invalidatesTags: ['Stores'],
    }),
    restoreStore: builder.mutation<Store, number>({
      query: (id) => ({ url: `/stores/${id}/restore`, method: 'PATCH' }),
      invalidatesTags: ['Stores'],
    }),

    getCategories: builder.query<Category[], void>({
      query: () => '/categories/',
      providesTags: ['Categories'],
    }),
    createCategory: builder.mutation<Category, { name: string }>({
      query: (body) => ({ url: '/categories/', method: 'POST', body }),
      invalidatesTags: ['Categories'],
    }),
    updateCategory: builder.mutation<Category, { id: number; body: { name: string } }>({
      query: ({ id, body }) => ({ url: `/categories/${id}`, method: 'PUT', body }),
      invalidatesTags: ['Categories'],
    }),
    deleteCategory: builder.mutation<void, number>({
      query: (id) => ({ url: `/categories/${id}`, method: 'DELETE' }),
      invalidatesTags: ['Categories'],
    }),
    restoreCategory: builder.mutation<Category, number>({
      query: (id) => ({ url: `/categories/${id}/restore`, method: 'PATCH' }),
      invalidatesTags: ['Categories'],
    }),

    getProductTypes: builder.query<ProductType[], void>({
      query: () => '/product-types/',
      providesTags: ['ProductTypes'],
    }),
    getProductTypesByCategory: builder.query<ProductType[], number>({
      query: (categoryId) => `/product-types/category/${categoryId}`,
      providesTags: ['ProductTypes'],
    }),
    createProductType: builder.mutation<ProductType, { name: string }>({
      query: (body) => ({ url: '/product-types/', method: 'POST', body }),
      invalidatesTags: ['ProductTypes'],
    }),
    updateProductType: builder.mutation<ProductType, { id: number; body: { name: string } }>({
      query: ({ id, body }) => ({ url: `/product-types/${id}`, method: 'PUT', body }),
      invalidatesTags: ['ProductTypes'],
    }),
    deleteProductType: builder.mutation<void, number>({
      query: (id) => ({ url: `/product-types/${id}`, method: 'DELETE' }),
      invalidatesTags: ['ProductTypes'],
    }),
    restoreProductType: builder.mutation<ProductType, number>({
      query: (id) => ({ url: `/product-types/${id}/restore`, method: 'PATCH' }),
      invalidatesTags: ['ProductTypes'],
    }),

    getProducts: builder.query<Product[], void>({
      query: () => '/products/',
      providesTags: ['Products'],
    }),
    searchProducts: builder.query<
      ProductSearchResult[],
      { q: string; store_id?: number }
    >({
      query: ({ q, store_id }) => ({
        url: '/products/search',
        params: store_id ? { q, store_id } : { q },
      }),
      providesTags: ['Products'],
    }),
    createProduct: builder.mutation<Product, Omit<Product, 'id'>>({
      query: (body) => ({ url: '/products/', method: 'POST', body }),
      invalidatesTags: ['Products'],
    }),
    updateProduct: builder.mutation<Product, { id: number; body: Omit<Product, 'id'> }>({
      query: ({ id, body }) => ({ url: `/products/${id}`, method: 'PUT', body }),
      invalidatesTags: ['Products'],
    }),
    deleteProduct: builder.mutation<void, number>({
      query: (id) => ({ url: `/products/${id}`, method: 'DELETE' }),
      invalidatesTags: ['Products'],
    }),
    restoreProduct: builder.mutation<Product, number>({
      query: (id) => ({ url: `/products/${id}/restore`, method: 'PATCH' }),
      invalidatesTags: ['Products'],
    }),

    getVendors: builder.query<Vendor[], void>({
      query: () => '/vendors/',
      providesTags: ['Vendors'],
    }),
    createVendor: builder.mutation<Vendor, Omit<Vendor, 'id'>>({
      query: (body) => ({ url: '/vendors/', method: 'POST', body }),
      invalidatesTags: ['Vendors'],
    }),
    updateVendor: builder.mutation<Vendor, { id: number; body: Omit<Vendor, 'id'> }>({
      query: ({ id, body }) => ({ url: `/vendors/${id}`, method: 'PUT', body }),
      invalidatesTags: ['Vendors'],
    }),
    deleteVendor: builder.mutation<void, number>({
      query: (id) => ({ url: `/vendors/${id}`, method: 'DELETE' }),
      invalidatesTags: ['Vendors'],
    }),
    restoreVendor: builder.mutation<Vendor, number>({
      query: (id) => ({ url: `/vendors/${id}/restore`, method: 'PATCH' }),
      invalidatesTags: ['Vendors'],
    }),

    getCompartments: builder.query<Compartment[], void>({
      query: () => '/compartments/',
      providesTags: ['Compartments'],
    }),
    createCompartment: builder.mutation<Compartment, Omit<Compartment, 'id'>>({
      query: (body) => ({ url: '/compartments/', method: 'POST', body }),
      invalidatesTags: ['Compartments'],
    }),
    updateCompartment: builder.mutation<
      Compartment,
      { id: number; body: Omit<Compartment, 'id'> }
    >({
      query: ({ id, body }) => ({
        url: `/compartments/${id}`,
        method: 'PUT',
        body,
      }),
      invalidatesTags: ['Compartments'],
    }),
    deleteCompartment: builder.mutation<void, number>({
      query: (id) => ({ url: `/compartments/${id}`, method: 'DELETE' }),
      invalidatesTags: ['Compartments'],
    }),

    getInventory: builder.query<InventoryItem[], void>({
      query: () => '/inventory/',
      providesTags: ['Inventory'],
    }),
    getInventoryByStore: builder.query<InventoryItem[], number>({
      query: (storeId) => `/inventory/store/${storeId}`,
      providesTags: ['Inventory'],
    }),
    getInventoryByStoreStatus: builder.query<
      InventoryItem[],
      { storeId: number; status: 'allocated' | 'unallocated' }
    >({
      query: ({ storeId, status }) => `/inventory/store/${storeId}/status/${status}`,
      providesTags: ['Inventory'],
    }),
    createInventory: builder.mutation<InventoryItem, Omit<InventoryItem, 'id'>>({
      query: (body) => ({ url: '/inventory/', method: 'POST', body }),
      invalidatesTags: ['Inventory', 'Products'],
    }),
    updateInventory: builder.mutation<
      InventoryItem,
      { id: number; body: Omit<InventoryItem, 'id'> }
    >({
      query: ({ id, body }) => ({
        url: `/inventory/${id}`,
        method: 'PUT',
        body,
      }),
      invalidatesTags: ['Inventory', 'Products'],
    }),
    deleteInventory: builder.mutation<void, number>({
      query: (id) => ({ url: `/inventory/${id}`, method: 'DELETE' }),
      invalidatesTags: ['Inventory', 'Products'],
    }),

    getPurchases: builder.query<Purchase[], void>({
      query: () => '/purchases/',
      providesTags: ['Purchases'],
    }),
    createPurchase: builder.mutation<Purchase, { store_id: number; vendor_id: number }>({
      query: (body) => ({ url: '/purchases/', method: 'POST', body }),
      invalidatesTags: ['Purchases'],
    }),
    getPurchaseItems: builder.query<PurchaseItem[], number>({
      query: (purchaseId) => `/purchase-items/purchase/${purchaseId}`,
      providesTags: (_result, _error, purchaseId) => [
        { type: 'PurchaseItems', id: purchaseId },
      ],
    }),
    createPurchaseItem: builder.mutation<PurchaseItem, Omit<PurchaseItem, 'id'>>({
      query: (body) => ({ url: '/purchase-items/', method: 'POST', body }),
      invalidatesTags: (_result, _error, body) => [
        { type: 'PurchaseItems', id: body.purchase_id },
      ],
    }),

    getBills: builder.query<Bill[], void>({
      query: () => '/bills/',
      providesTags: ['Bills'],
    }),
    getBillsByStore: builder.query<Bill[], number>({
      query: (storeId) => `/bills/store/${storeId}`,
      providesTags: ['Bills'],
    }),
    createBill: builder.mutation<Bill, { store_id: number }>({
      query: (body) => ({ url: '/bills/', method: 'POST', body }),
      invalidatesTags: ['Bills'],
    }),
    getBillItems: builder.query<BillItem[], number>({
      query: (billId) => `/bill-items/bill/${billId}`,
      providesTags: (_result, _error, billId) => [{ type: 'BillItems', id: billId }],
    }),
    createBillItem: builder.mutation<BillItem, Omit<BillItem, 'id'>>({
      query: (body) => ({ url: '/bill-items/', method: 'POST', body }),
      invalidatesTags: (_result, _error, body) => [{ type: 'BillItems', id: body.bill_id }],
    }),

    getProductSuggestions: builder.query<ProductSuggestion[], void>({
      query: () => '/product-suggestions/',
      providesTags: ['ProductSuggestions'],
    }),
    createProductSuggestion: builder.mutation<
      ProductSuggestion,
      { name: string; barcode?: string | null; suggested_by?: string | null }
    >({
      query: (body) => ({ url: '/product-suggestions/', method: 'POST', body }),
      invalidatesTags: ['ProductSuggestions'],
    }),
    getCategorySuggestions: builder.query<CategorySuggestion[], void>({
      query: () => '/category-suggestions/',
      providesTags: ['CategorySuggestions'],
    }),
    createCategorySuggestion: builder.mutation<
      CategorySuggestion,
      { name: string; suggested_by?: string | null }
    >({
      query: (body) => ({ url: '/category-suggestions/', method: 'POST', body }),
      invalidatesTags: ['CategorySuggestions'],
    }),
  }),
})

export const {
  useGetStoresQuery,
  useCreateStoreMutation,
  useUpdateStoreMutation,
  useDeleteStoreMutation,
  useRestoreStoreMutation,
  useGetCategoriesQuery,
  useCreateCategoryMutation,
  useUpdateCategoryMutation,
  useDeleteCategoryMutation,
  useRestoreCategoryMutation,
  useGetProductTypesQuery,
  useGetProductTypesByCategoryQuery,
  useCreateProductTypeMutation,
  useUpdateProductTypeMutation,
  useDeleteProductTypeMutation,
  useRestoreProductTypeMutation,
  useGetProductsQuery,
  useSearchProductsQuery,
  useCreateProductMutation,
  useUpdateProductMutation,
  useDeleteProductMutation,
  useRestoreProductMutation,
  useGetVendorsQuery,
  useCreateVendorMutation,
  useUpdateVendorMutation,
  useDeleteVendorMutation,
  useRestoreVendorMutation,
  useGetCompartmentsQuery,
  useCreateCompartmentMutation,
  useUpdateCompartmentMutation,
  useDeleteCompartmentMutation,
  useGetInventoryQuery,
  useGetInventoryByStoreQuery,
  useGetInventoryByStoreStatusQuery,
  useCreateInventoryMutation,
  useUpdateInventoryMutation,
  useDeleteInventoryMutation,
  useGetPurchasesQuery,
  useCreatePurchaseMutation,
  useGetPurchaseItemsQuery,
  useCreatePurchaseItemMutation,
  useGetBillsQuery,
  useGetBillsByStoreQuery,
  useCreateBillMutation,
  useGetBillItemsQuery,
  useCreateBillItemMutation,
  useGetProductSuggestionsQuery,
  useCreateProductSuggestionMutation,
  useGetCategorySuggestionsQuery,
  useCreateCategorySuggestionMutation,
} = catalogApi
