import { type FormEvent, useMemo, useState } from 'react'
import { toast } from 'react-toastify'
import {
  useCreateCategorySuggestionMutation,
  useCreateProductSuggestionMutation,
  useGetCategorySuggestionsQuery,
  useGetProductSuggestionsQuery,
} from '../features/catalog/catalogApi'
import { Button } from '../components/ui/Button'
import { DataTable } from '../components/ui/DataTable'
import { FieldLabel, TextInput } from '../components/ui/Field'
import { Modal } from '../components/ui/Modal'
import { PageHeader } from '../components/ui/PageHeader'
import { getErrorMessage } from '../lib/errors'
import type { CategorySuggestion, ProductSuggestion } from '../types/api'

export function SuggestionsPage() {
  const { data: products = [], isLoading: productsLoading } = useGetProductSuggestionsQuery()
  const { data: categories = [], isLoading: categoriesLoading } =
    useGetCategorySuggestionsQuery()
  const [createProductSuggestion, productState] = useCreateProductSuggestionMutation()
  const [createCategorySuggestion, categoryState] = useCreateCategorySuggestionMutation()
  const [productOpen, setProductOpen] = useState(false)
  const [categoryOpen, setCategoryOpen] = useState(false)
  const [productForm, setProductForm] = useState({
    name: '',
    barcode: '',
    suggested_by: '',
  })
  const [categoryForm, setCategoryForm] = useState({ name: '', suggested_by: '' })

  const productColumns = useMemo(
    () => [
      { key: 'id', header: 'ID', render: (row: ProductSuggestion) => row.id },
      { key: 'name', header: 'Product', render: (row: ProductSuggestion) => row.name },
      {
        key: 'barcode',
        header: 'Barcode',
        render: (row: ProductSuggestion) => row.barcode || '—',
      },
      {
        key: 'by',
        header: 'Suggested by',
        render: (row: ProductSuggestion) => row.suggested_by || '—',
      },
    ],
    [],
  )

  const categoryColumns = useMemo(
    () => [
      { key: 'id', header: 'ID', render: (row: CategorySuggestion) => row.id },
      { key: 'name', header: 'Category', render: (row: CategorySuggestion) => row.name },
      {
        key: 'by',
        header: 'Suggested by',
        render: (row: CategorySuggestion) => row.suggested_by || '—',
      },
    ],
    [],
  )

  async function onProductSubmit(event: FormEvent) {
    event.preventDefault()
    try {
      await createProductSuggestion({
        name: productForm.name,
        barcode: productForm.barcode || null,
        suggested_by: productForm.suggested_by || null,
      }).unwrap()
      toast.success('Product suggestion saved')
      setProductOpen(false)
      setProductForm({ name: '', barcode: '', suggested_by: '' })
    } catch (error) {
      toast.error(getErrorMessage(error, 'Could not save product suggestion'))
    }
  }

  async function onCategorySubmit(event: FormEvent) {
    event.preventDefault()
    try {
      await createCategorySuggestion({
        name: categoryForm.name,
        suggested_by: categoryForm.suggested_by || null,
      }).unwrap()
      toast.success('Category suggestion saved')
      setCategoryOpen(false)
      setCategoryForm({ name: '', suggested_by: '' })
    } catch (error) {
      toast.error(getErrorMessage(error, 'Could not save category suggestion'))
    }
  }

  return (
    <div>
      <PageHeader
        title="Suggestions"
        subtitle="Capture missing product or category master data using the backend suggestion APIs."
        actions={
          <div className="flex flex-wrap gap-2">
            <Button variant="secondary" onClick={() => setCategoryOpen(true)}>
              Suggest category
            </Button>
            <Button onClick={() => setProductOpen(true)}>Suggest product</Button>
          </div>
        }
      />

      <div className="grid gap-5">
        <section>
          <h2 className="mb-3 text-base font-semibold tracking-tight">Product suggestions</h2>
          <DataTable
            columns={productColumns}
            rows={products}
            rowKey={(row) => row.id}
            loading={productsLoading}
            emptyTitle="No product suggestions"
            emptyDescription="Suggest a missing product when it is not in the catalog yet."
          />
        </section>
        <section>
          <h2 className="mb-3 text-base font-semibold tracking-tight">Category suggestions</h2>
          <DataTable
            columns={categoryColumns}
            rows={categories}
            rowKey={(row) => row.id}
            loading={categoriesLoading}
            emptyTitle="No category suggestions"
            emptyDescription="Suggest a missing category when it is not in master data yet."
          />
        </section>
      </div>

      <Modal
        open={productOpen}
        title="Suggest product"
        onClose={() => setProductOpen(false)}
        footer={
          <>
            <Button variant="secondary" onClick={() => setProductOpen(false)} type="button">
              Cancel
            </Button>
            <Button form="product-suggestion-form" disabled={productState.isLoading}>
              Save
            </Button>
          </>
        }
      >
        <form id="product-suggestion-form" className="space-y-4" onSubmit={onProductSubmit}>
          <div>
            <FieldLabel>Name</FieldLabel>
            <TextInput
              value={productForm.name}
              onChange={(e) => setProductForm((prev) => ({ ...prev, name: e.target.value }))}
              required
            />
          </div>
          <div>
            <FieldLabel>Barcode</FieldLabel>
            <TextInput
              value={productForm.barcode}
              onChange={(e) =>
                setProductForm((prev) => ({ ...prev, barcode: e.target.value }))
              }
            />
          </div>
          <div>
            <FieldLabel>Suggested by</FieldLabel>
            <TextInput
              value={productForm.suggested_by}
              onChange={(e) =>
                setProductForm((prev) => ({ ...prev, suggested_by: e.target.value }))
              }
            />
          </div>
        </form>
      </Modal>

      <Modal
        open={categoryOpen}
        title="Suggest category"
        onClose={() => setCategoryOpen(false)}
        footer={
          <>
            <Button variant="secondary" onClick={() => setCategoryOpen(false)} type="button">
              Cancel
            </Button>
            <Button form="category-suggestion-form" disabled={categoryState.isLoading}>
              Save
            </Button>
          </>
        }
      >
        <form id="category-suggestion-form" className="space-y-4" onSubmit={onCategorySubmit}>
          <div>
            <FieldLabel>Name</FieldLabel>
            <TextInput
              value={categoryForm.name}
              onChange={(e) =>
                setCategoryForm((prev) => ({ ...prev, name: e.target.value }))
              }
              required
            />
          </div>
          <div>
            <FieldLabel>Suggested by</FieldLabel>
            <TextInput
              value={categoryForm.suggested_by}
              onChange={(e) =>
                setCategoryForm((prev) => ({ ...prev, suggested_by: e.target.value }))
              }
            />
          </div>
        </form>
      </Modal>
    </div>
  )
}
