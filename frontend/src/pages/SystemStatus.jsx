import { useEffect, useState } from 'react'
import { getHealth, getDatabaseHealth, getStatus } from '../services/systemService'
import DatabaseTest from '../components/DatabaseTest'

const checks = [
  { name: 'Backend', request: getHealth, format: (d) => d.status },
  { name: 'Database', request: getDatabaseHealth, format: (d) => `${d.status}, pgvector ${d.pgvector_version}` },
  { name: 'Application', request: getStatus, format: (d) => `${d.api_status}, ${d.environment}` },
]

function explain(error) {
  if (error.response) return error.response.data?.message ?? `Error ${error.response.status}`
  if (error.code === 'ECONNABORTED') return 'The request timed out. Try again.'
  return 'Cannot reach the backend. Check that it is running.'
}

function runChecks() {
  return Promise.all(
    checks.map(async ({ name, request, format }) => {
      try {
        return { name, ok: true, detail: format(await request()) }
      } catch (error) {
        return { name, ok: false, detail: explain(error) }
      }
    })
  )
}

export default function SystemStatus() {
  const [results, setResults] = useState(null) // null means loading

  useEffect(() => {
    runChecks().then(setResults)
  }, [])

  function refresh() {
    setResults(null)
    runChecks().then(setResults)
  }

  return (
    <main className="mx-auto max-w-xl space-y-6 p-8">
      <h1 className="font-serif text-4xl">System status</h1>
      {results === null ? (
        <p role="status">Checking connections...</p>
      ) : (
        <ul className="border-t border-ink">
          {results.map((result) => (
            <li key={result.name} className="border-b border-line py-4">
              <p className="font-semibold">{result.name}</p>
              <p className={result.ok ? 'text-olive-dark' : 'text-orange-dark'}>
                {result.ok ? 'Working' : 'Failed'}: {result.detail}
              </p>
            </li>
          ))}
        </ul>
      )}
      <button onClick={refresh} disabled={results === null} className="rounded border border-ink px-4 py-2 disabled:opacity-50">
        Check again
      </button>
        <DatabaseTest />
    </main>
  )
}