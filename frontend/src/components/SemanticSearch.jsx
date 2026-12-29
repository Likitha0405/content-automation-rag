import { useState } from 'react'
import { semanticSearch } from '../services/searchService'
import { errorMessage } from '../utils/errors'

export default function SemanticSearch() {
  const [query, setQuery] = useState('')
  const [response, setResponse] = useState(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  async function handleSubmit(event) {
    event.preventDefault()
    setBusy(true)
    setError('')
    setResponse(null)
    try {
      setResponse(await semanticSearch({ query }))
    } catch (e) {
      setError(errorMessage(e))
    } finally {
      setBusy(false)
    }
  }

  return (
    <section className="space-y-4 border-y border-line py-6">
      <h2 className="font-serif text-2xl">Search your documents</h2>
      <form onSubmit={handleSubmit} className="flex flex-wrap gap-3">
        <input
          aria-label="Question"
          placeholder="What products does the brand sell?"
          required
          minLength={3}
          maxLength={500}
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          className="min-w-52 flex-1 rounded border border-field bg-paper px-3 py-2"
        />
        <button disabled={busy} className="rounded bg-orange-dark px-5 py-2 font-semibold text-white hover:bg-ink disabled:opacity-50">
          {busy ? 'Searching...' : 'Search'}
        </button>
      </form>

      <p role="status" className="text-orange-dark">{error}</p>

      {response?.count === 0 && <p>Nothing relevant was found in your documents.</p>}
      {response?.count > 0 && (
        <p className="text-olive-dark">
          {response.count} passages for “{response.query}”. A lower distance means a closer match.
        </p>
      )}

      {response?.results.map((result) => (
        <article key={result.chunk_id} className="border border-line bg-paper p-5">
          <p className="font-semibold">
            {result.filename}{result.page_number ? `, page ${result.page_number}` : ''}
          </p>
          <p className="text-olive-dark">Distance {result.distance.toFixed(3)}</p>
          <p className="mt-2 whitespace-pre-wrap">
            {result.content.length > 300 ? `${result.content.slice(0, 300)}...` : result.content}
          </p>
          {result.content.length > 300 && (
            <details className="mt-2">
              <summary className="cursor-pointer text-orange-dark">Show full passage</summary>
              <p className="mt-2 whitespace-pre-wrap">{result.content}</p>
            </details>
          )}
        </article>
      ))}
    </section>
  )
}