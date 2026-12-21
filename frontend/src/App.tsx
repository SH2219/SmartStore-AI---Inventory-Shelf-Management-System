import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { ToastContainer } from 'react-toastify'
import { ProtectedRoute } from './components/auth/ProtectedRoute'
import { AppLayout } from './components/layout/AppLayout'
import { AiAskPage } from './pages/AiAskPage'
import { BillsPage } from './pages/BillsPage'
import { CategoriesPage } from './pages/CategoriesPage'
import { CompartmentsPage } from './pages/CompartmentsPage'
import { DashboardPage } from './pages/DashboardPage'
import { InventoryPage } from './pages/InventoryPage'
import { LoginPage } from './pages/LoginPage'
import { ProductsPage } from './pages/ProductsPage'
import { ProductTypesPage } from './pages/ProductTypesPage'
import { PurchasesPage } from './pages/PurchasesPage'
import { StoresPage } from './pages/StoresPage'
import { SuggestionsPage } from './pages/SuggestionsPage'
import { VendorsPage } from './pages/VendorsPage'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route element={<ProtectedRoute />}>
          <Route element={<AppLayout />}>
            <Route path="/" element={<DashboardPage />} />
            <Route path="/stores" element={<StoresPage />} />
            <Route path="/categories" element={<CategoriesPage />} />
            <Route path="/product-types" element={<ProductTypesPage />} />
            <Route path="/products" element={<ProductsPage />} />
            <Route path="/vendors" element={<VendorsPage />} />
            <Route path="/compartments" element={<CompartmentsPage />} />
            <Route path="/inventory" element={<InventoryPage />} />
            <Route path="/purchases" element={<PurchasesPage />} />
            <Route path="/bills" element={<BillsPage />} />
            <Route path="/suggestions" element={<SuggestionsPage />} />
            <Route path="/ai" element={<AiAskPage />} />
          </Route>
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
      <ToastContainer position="top-right" autoClose={2800} newestOnTop closeOnClick />
    </BrowserRouter>
  )
}
