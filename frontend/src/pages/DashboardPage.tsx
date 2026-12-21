import { Boxes, Package, Sparkles, Store, Tags, Truck, Warehouse } from 'lucide-react'
import { useMemo } from 'react'
import { Link } from 'react-router-dom'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import {
  useGetCategoriesQuery,
  useGetCompartmentsQuery,
  useGetInventoryQuery,
  useGetProductTypesQuery,
  useGetProductsQuery,
  useGetStoresQuery,
  useGetVendorsQuery,
} from '../features/catalog/catalogApi'
import { ChartCard } from '../components/dashboard/ChartCard'
import { Button } from '../components/ui/Button'
import { KpiCard } from '../components/ui/KpiCard'
import { PageHeader } from '../components/ui/PageHeader'
import { StatusBadge } from '../components/ui/StatusBadge'
import { SurfaceCard } from '../components/ui/SurfaceCard'
import {
  compartmentUtilization,
  productsByType,
  statusQuantityBreakdown,
  stockByStore,
  sumQuantity,
  topProductsByQuantity,
} from '../lib/dashboardMetrics'

const tooltipStyle = {
  borderRadius: 12,
  border: '1px solid var(--color-line)',
  background: '#fff',
  boxShadow: 'var(--shadow-card)',
  fontSize: 12,
}

const axisTick = { fill: '#6a7080', fontSize: 11 }

export function DashboardPage() {
  const { data: stores = [], isLoading: storesLoading } = useGetStoresQuery()
  const { data: products = [], isLoading: productsLoading } = useGetProductsQuery()
  const { data: productTypes = [] } = useGetProductTypesQuery()
  const { data: categories = [] } = useGetCategoriesQuery()
  const { data: vendors = [] } = useGetVendorsQuery()
  const { data: compartments = [], isLoading: compartmentsLoading } = useGetCompartmentsQuery()
  const { data: inventory = [], isLoading: inventoryLoading } = useGetInventoryQuery()

  const loading = storesLoading || productsLoading || compartmentsLoading || inventoryLoading

  const metrics = useMemo(() => {
    const status = statusQuantityBreakdown(inventory)
    const byStore = stockByStore(inventory, stores)
    const topProducts = topProductsByQuantity(inventory, products)
    const byType = productsByType(products, productTypes)
    const utilization = compartmentUtilization(inventory, compartments)
    const totalUnits = sumQuantity(inventory)
    const allocatedUnits = status.find((item) => item.name === 'Allocated')?.value ?? 0
    const unallocatedUnits = status.find((item) => item.name === 'Unallocated')?.value ?? 0
    const allocationRate =
      totalUnits > 0 ? Math.round((allocatedUnits / totalUnits) * 100) : 0

    return {
      status,
      byStore,
      topProducts,
      byType,
      utilization,
      totalUnits,
      allocatedUnits,
      unallocatedUnits,
      allocationRate,
    }
  }, [inventory, stores, products, productTypes, compartments])

  const hasChartData = inventory.length > 0 || products.length > 0

  return (
    <div>
      <PageHeader
        title="Operations overview"
        subtitle="Live stock, placement, and catalog health from your SmartStore data."
        actions={
          <div className="flex flex-wrap gap-2">
            <Link to="/inventory" className="cursor-pointer">
              <Button variant="secondary">Place inventory</Button>
            </Link>
            <Link to="/ai" className="cursor-pointer">
              <Button>
                <Sparkles size={16} />
                Ask AI
              </Button>
            </Link>
          </div>
        }
      />

      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        <KpiCard
          label="Total units"
          value={loading ? '—' : metrics.totalUnits}
          hint={`${metrics.allocationRate}% allocated`}
          icon={<Boxes size={18} />}
        />
        <KpiCard
          label="Stores"
          value={loading ? '—' : stores.length}
          hint={`${compartments.length} compartments`}
          icon={<Store size={18} />}
        />
        <KpiCard
          label="Products"
          value={loading ? '—' : products.length}
          hint={`${productTypes.length} types · ${categories.length} categories`}
          icon={<Package size={18} />}
        />
        <KpiCard
          label="Vendors"
          value={loading ? '—' : vendors.length}
          hint={`${metrics.unallocatedUnits} units awaiting placement`}
          icon={<Truck size={18} />}
        />
      </div>

      <div className="mt-5 grid gap-4 xl:grid-cols-[1.1fr_1.4fr]">
        <ChartCard
          title="Allocation mix"
          subtitle="Quantity weighted — allocated vs waiting for a shelf"
        >
          <div className="relative h-64">
            {metrics.status.every((item) => item.value === 0) ? (
              <EmptyChart message="No inventory quantity yet. Add stock rows to see allocation mix." />
            ) : (
              <>
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={metrics.status}
                      dataKey="value"
                      nameKey="name"
                      innerRadius={58}
                      outerRadius={88}
                      paddingAngle={3}
                      stroke="none"
                    >
                      {metrics.status.map((entry) => (
                        <Cell key={entry.name} fill={entry.fill} />
                      ))}
                    </Pie>
                    <Tooltip contentStyle={tooltipStyle} />
                  </PieChart>
                </ResponsiveContainer>
                <div className="pointer-events-none absolute inset-0 flex items-center justify-center">
                  <div className="text-center">
                    <p className="text-2xl font-semibold tracking-tight">{metrics.allocationRate}%</p>
                    <p className="text-[11px] font-semibold uppercase tracking-[0.14em] text-[var(--color-muted)]">
                      Allocated
                    </p>
                  </div>
                </div>
              </>
            )}
          </div>
          <div className="mt-1 flex flex-wrap justify-center gap-4 px-2 pb-2">
            {metrics.status.map((item) => (
              <div key={item.name} className="flex items-center gap-2 text-sm">
                <span
                  className="h-2.5 w-2.5 rounded-full"
                  style={{ background: item.fill }}
                />
                <span className="text-[var(--color-muted)]">{item.name}</span>
                <span className="font-semibold tabular-nums">{item.value}</span>
              </div>
            ))}
          </div>
        </ChartCard>

        <ChartCard
          title="Stock by store"
          subtitle="Allocated and unallocated units across locations"
        >
          <div className="h-72">
            {metrics.byStore.length === 0 ? (
              <EmptyChart message="No store stock yet. Create stores and inventory to populate this chart." />
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={metrics.byStore} barGap={4} barCategoryGap="28%">
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e5ec" vertical={false} />
                  <XAxis dataKey="store" tick={axisTick} axisLine={false} tickLine={false} />
                  <YAxis tick={axisTick} axisLine={false} tickLine={false} width={36} />
                  <Tooltip contentStyle={tooltipStyle} cursor={{ fill: 'rgba(18,20,26,0.04)' }} />
                  <Bar dataKey="allocated" stackId="stock" fill="#1f6b4a" radius={[0, 0, 0, 0]} />
                  <Bar
                    dataKey="unallocated"
                    stackId="stock"
                    fill="#b08d57"
                    radius={[6, 6, 0, 0]}
                  />
                </BarChart>
              </ResponsiveContainer>
            )}
          </div>
        </ChartCard>
      </div>

      <div className="mt-4 grid gap-4 lg:grid-cols-2">
        <ChartCard
          title="Top products on hand"
          subtitle="Highest total quantity across all inventory rows"
        >
          <div className="h-72">
            {metrics.topProducts.length === 0 ? (
              <EmptyChart message="No product stock totals yet." />
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={metrics.topProducts}
                  layout="vertical"
                  margin={{ left: 8, right: 12 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e5ec" horizontal={false} />
                  <XAxis type="number" tick={axisTick} axisLine={false} tickLine={false} />
                  <YAxis
                    type="category"
                    dataKey="name"
                    width={88}
                    tick={axisTick}
                    axisLine={false}
                    tickLine={false}
                  />
                  <Tooltip contentStyle={tooltipStyle} cursor={{ fill: 'rgba(18,20,26,0.04)' }} />
                  <Bar dataKey="quantity" fill="#12141a" radius={[0, 8, 8, 0]} barSize={18} />
                </BarChart>
              </ResponsiveContainer>
            )}
          </div>
        </ChartCard>

        <ChartCard
          title="Catalog by product type"
          subtitle="How products are distributed across types"
        >
          <div className="h-72">
            {metrics.byType.length === 0 ? (
              <EmptyChart message="Add products and product types to see catalog distribution." />
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={metrics.byType} barCategoryGap="28%">
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e5ec" vertical={false} />
                  <XAxis dataKey="name" tick={axisTick} axisLine={false} tickLine={false} />
                  <YAxis
                    allowDecimals={false}
                    tick={axisTick}
                    axisLine={false}
                    tickLine={false}
                    width={28}
                  />
                  <Tooltip contentStyle={tooltipStyle} cursor={{ fill: 'rgba(18,20,26,0.04)' }} />
                  <Bar dataKey="count" fill="#8b7355" radius={[8, 8, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            )}
          </div>
        </ChartCard>
      </div>

      <div className="mt-4 grid gap-4 xl:grid-cols-[1.35fr_1fr]">
        <ChartCard
          title="Compartment utilization"
          subtitle="Allocated stock vs capacity where capacity is set"
        >
          <div className="h-80">
            {metrics.utilization.length === 0 ? (
              <EmptyChart message="Create compartments to track shelf utilization." />
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={metrics.utilization}
                  layout="vertical"
                  margin={{ left: 8, right: 12 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e5ec" horizontal={false} />
                  <XAxis
                    type="number"
                    domain={[0, 100]}
                    tickFormatter={(value) => `${value}%`}
                    tick={axisTick}
                    axisLine={false}
                    tickLine={false}
                  />
                  <YAxis
                    type="category"
                    dataKey="name"
                    width={96}
                    tick={axisTick}
                    axisLine={false}
                    tickLine={false}
                  />
                  <Tooltip
                    contentStyle={tooltipStyle}
                    formatter={(value, name, item) => {
                      if (name === 'utilization') {
                        const payload = item?.payload as {
                          stock?: number
                          capacity?: number
                        }
                        return [
                          `${value}% · ${payload?.stock ?? 0}/${payload?.capacity || '—'}`,
                          'Utilization',
                        ]
                      }
                      return [value, name]
                    }}
                    cursor={{ fill: 'rgba(18,20,26,0.04)' }}
                  />
                  <Bar dataKey="utilization" radius={[0, 8, 8, 0]} barSize={16}>
                    {metrics.utilization.map((entry) => (
                      <Cell
                        key={entry.name}
                        fill={
                          entry.utilization >= 90
                            ? '#b42318'
                            : entry.utilization >= 70
                              ? '#b08d57'
                              : '#1f6b4a'
                        }
                      />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            )}
          </div>
        </ChartCard>

        <div className="grid gap-4">
          <SurfaceCard className="p-5 sm:p-6">
            <div className="flex items-center gap-2">
              <Warehouse size={18} className="text-[var(--color-brass)]" />
              <h2 className="text-base font-semibold tracking-tight">Placement health</h2>
            </div>
            <div className="mt-4 space-y-3">
              <HealthRow
                label="Allocated units"
                value={String(metrics.allocatedUnits)}
                tone="success"
              />
              <HealthRow
                label="Unallocated units"
                value={String(metrics.unallocatedUnits)}
                tone="warning"
              />
              <HealthRow
                label="Inventory rows"
                value={String(inventory.length)}
                tone="neutral"
              />
              <HealthRow
                label="Open compartments"
                value={String(compartments.length)}
                tone="neutral"
              />
            </div>
            <p className="mt-4 text-sm leading-relaxed text-[var(--color-muted)]">
              Charts aggregate live list data from stores, products, compartments, and inventory.
              No separate analytics endpoint is required.
            </p>
          </SurfaceCard>

          <SurfaceCard className="p-5 sm:p-6">
            <div className="flex items-center gap-2">
              <Tags size={18} className="text-[var(--color-brass)]" />
              <h2 className="text-base font-semibold tracking-tight">Quick links</h2>
            </div>
            <div className="mt-4 grid gap-2">
              {[
                ['Manage stores', '/stores'],
                ['Review products', '/products'],
                ['Place unallocated stock', '/inventory'],
                ['Record a purchase', '/purchases'],
                ['Record a bill', '/bills'],
                ['Ask shelf AI', '/ai'],
              ].map(([label, to]) => (
                <Link key={to} to={to} className="cursor-pointer">
                  <Button variant="secondary" className="w-full justify-start">
                    {label}
                  </Button>
                </Link>
              ))}
            </div>
            {!hasChartData && !loading ? (
              <p className="mt-4 text-sm text-[var(--color-muted)]">
                Seed catalog and inventory data to unlock the full chart suite.
              </p>
            ) : null}
          </SurfaceCard>
        </div>
      </div>
    </div>
  )
}

function HealthRow({
  label,
  value,
  tone,
}: {
  label: string
  value: string
  tone: 'neutral' | 'success' | 'warning'
}) {
  return (
    <div className="flex items-center justify-between rounded-[var(--radius-control)] bg-[#f5f6f8] px-3.5 py-3">
      <span className="text-sm text-[var(--color-muted)]">{label}</span>
      <StatusBadge label={value} tone={tone} />
    </div>
  )
}

function EmptyChart({ message }: { message: string }) {
  return (
    <div className="grid h-full place-items-center px-6 text-center">
      <p className="max-w-xs text-sm leading-relaxed text-[var(--color-muted)]">{message}</p>
    </div>
  )
}
