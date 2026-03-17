import { ChangeEvent, FormEvent, useEffect, useState } from 'react'

type Tenant = { id: number; name: string }
type Dataset = { id: number; name: string; row_count: number }
type Report = {
  dataset_id: number
  dataset_name: string
  row_count: number
  profile: { row_count: number; numeric_columns: string[] }
  kpis: Array<{ metric: string; mean: number; median: number; p95: number }>
  anomalies: Array<{ metric: string; row_index: number; value: number; score: number }>
  forecast: Array<{ step: number; metric: string; predicted_value: number }>
  summary: string
}

const API = 'http://localhost:8000/api/v1'

export function App() {
  const [tenants, setTenants] = useState<Tenant[]>([])
  const [tenantName, setTenantName] = useState('')
  const [selectedTenant, setSelectedTenant] = useState<number | null>(null)
  const [dataset, setDataset] = useState<Dataset | null>(null)
  const [report, setReport] = useState<Report | null>(null)

  useEffect(() => {
    fetch(`${API}/tenants`).then(async (res) => setTenants(await res.json()))
  }, [])

  const createTenant = async (e: FormEvent) => {
    e.preventDefault()
    if (!tenantName.trim()) return
    const res = await fetch(`${API}/tenants`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name: tenantName.trim() }),
    })

    if (!res.ok) {
      alert('Unable to create enterprise tenant')
      return
    }

    const tenant = (await res.json()) as Tenant
    setTenants((prev) => [tenant, ...prev])
    setSelectedTenant(tenant.id)
    setTenantName('')
  }

  const uploadDataset = async (e: ChangeEvent<HTMLInputElement>) => {
    if (!e.target.files?.[0] || !selectedTenant) return
    const form = new FormData()
    form.append('file', e.target.files[0])

    const res = await fetch(`${API}/tenants/${selectedTenant}/datasets`, {
      method: 'POST',
      body: form,
    })

    if (!res.ok) {
      alert('Upload failed. Please use a valid CSV file.')
      return
    }

    const ds = (await res.json()) as Dataset
    setDataset(ds)
    const reportRes = await fetch(`${API}/datasets/${ds.id}/report`)
    setReport(await reportRes.json())
  }

  const deleteDataset = async () => {
    if (!dataset) return
    const allowed = window.confirm(
      `Are you sure you want to delete ${dataset.name}? This action cannot be undone.`,
    )
    if (!allowed) return

    await fetch(`${API}/datasets/${dataset.id}`, { method: 'DELETE' })
    setDataset(null)
    setReport(null)
    alert('Dataset deleted successfully.')
  }

  return (
    <main className="layout">
      <h1>SigmaLens · AI Data Intelligence Agent</h1>
      <p>Upload Dataset → Profiling → KPI Detection → Anomaly Detection → Forecast → Insight Report</p>

      <section className="card">
        <h2>Multi-tenant Enterprise Setup</h2>
        <form onSubmit={createTenant}>
          <input
            value={tenantName}
            onChange={(e) => setTenantName(e.target.value)}
            placeholder="Enter enterprise name"
          />
          <button type="submit">Create Enterprise</button>
        </form>

        <select value={selectedTenant ?? ''} onChange={(e) => setSelectedTenant(Number(e.target.value))}>
          <option value="">Select enterprise</option>
          {tenants.map((tenant) => (
            <option key={tenant.id} value={tenant.id}>
              {tenant.name}
            </option>
          ))}
        </select>
      </section>

      <section className="card">
        <h2>Upload Dataset (CSV)</h2>
        <input type="file" accept=".csv" onChange={uploadDataset} disabled={!selectedTenant} />
      </section>

      {dataset && (
        <section className="card">
          <h2>Dataset</h2>
          <p>
            {dataset.name} · {dataset.row_count} rows
          </p>
          <button className="danger" onClick={deleteDataset}>
            Delete Dataset
          </button>
        </section>
      )}

      {report && (
        <section className="card">
          <h2>Insight Report</h2>
          <p>{report.summary}</p>
          <h3>KPIs</h3>
          <ul>
            {report.kpis.map((kpi) => (
              <li key={kpi.metric}>
                {kpi.metric}: mean {kpi.mean.toFixed(2)}, median {kpi.median.toFixed(2)}, p95 {kpi.p95.toFixed(2)}
              </li>
            ))}
          </ul>
          <h3>Anomalies</h3>
          <ul>
            {report.anomalies.slice(0, 10).map((anomaly, idx) => (
              <li key={`${anomaly.metric}-${idx}`}>
                Row {anomaly.row_index} · {anomaly.metric} · value {anomaly.value.toFixed(2)} · score {anomaly.score.toFixed(2)}
              </li>
            ))}
          </ul>
          <h3>Forecast</h3>
          <ul>
            {report.forecast.map((point) => (
              <li key={point.step}>
                +{point.step}: {point.metric} → {point.predicted_value.toFixed(2)}
              </li>
            ))}
          </ul>
        </section>
      )}
    </main>
  )
}
