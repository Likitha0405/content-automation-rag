import { useEffect, useState } from 'react'
import { Upload, Trash2, Eye, RefreshCw } from 'lucide-react'
import Modal from '../components/ui/Modal'
import { listDocuments, getDocumentText, deleteDocument, uploadDocument, processDocument, getProcessing } from '../services/documentService'
import { errorMessage } from '../utils/errors'
import SemanticSearch from '../components/SemanticSearch'
import AskKnowledge from '../components/AskKnowledge'

const MAX_MB = 10
const labels = { uploaded: 'Uploaded', extracting: 'Extracting', chunking: 'Chunking', embedding: 'Embedding', ready: 'Completed', failed: 'Failed' }
const field = 'rounded border border-field bg-paper px-3 py-2'
const button = 'rounded border border-ink px-3 py-1.5 hover:bg-parchment disabled:opacity-40'
const size = (bytes) => (bytes < 1048576 ? `${Math.ceil(bytes / 1024)} KB` : `${(bytes / 1048576).toFixed(1)} MB`)

export default function Knowledge() {
  const [query, setQuery] = useState({ file_type: '', status: '', page: 1 })
  const [data, setData] = useState(null)
  const [reload, setReload] = useState(0)
  const [busy, setBusy] = useState('')
  const [messages, setMessages] = useState([])
  const [error, setError] = useState('')
  const [preview, setPreview] = useState(null)
  const [target, setTarget] = useState(null)

  useEffect(() => {
    let active = true
    const params = { page: query.page, file_type: query.file_type || undefined, status: query.status || undefined }
    listDocuments(params)
      .then((result) => { if (active) { setData(result); setError('') } })
      .catch((e) => { if (active) setError(errorMessage(e)) })
    return () => { active = false }
  }, [query, reload])

  async function addFiles(fileList) {
    if (busy) return
    const results = []
    for (const file of Array.from(fileList)) {
      if (!/\.(pdf|docx|txt)$/i.test(file.name)) {
        results.push(`${file.name}: only PDF, DOCX and TXT files are allowed.`)
      } else if (file.size > MAX_MB * 1024 * 1024) {
        results.push(`${file.name}: larger than ${MAX_MB} MB.`)
      } else {
        try {
          const saved = await uploadDocument(file, (percent) =>
            setBusy(percent < 100 ? `Uploading ${file.name}: ${percent}%` : `Processing ${file.name}...`))
          results.push(saved.status === 'ready'
            ? `${file.name}: completed, ${saved.chunk_count} chunks.`
            : `${file.name}: ${saved.error_message}`)
        } catch (e) {
          results.push(`${file.name}: ${errorMessage(e)}`)
        }
      }
    }
    setBusy('')
    setMessages(results)
    setQuery({ file_type: '', status: '', page: 1 })
    setReload((n) => n + 1)
  }

  async function runProcessing(doc) {
    setBusy(`Processing ${doc.filename}...`)
    setMessages([])
    setPreview(null)
    try {
      const result = await processDocument(doc.id)
      setMessages([result.error_message
        ? `${doc.filename}: ${result.error_message}`
        : `${doc.filename}: completed, ${result.chunk_count} chunks.`])
    } catch (e) {
      setMessages([`${doc.filename}: ${errorMessage(e)}`])
    }
    setBusy('')
    setReload((n) => n + 1)
  }

  async function showDetails(doc) {
    try {
      const [info, content] = await Promise.all([getProcessing(doc.id), getDocumentText(doc.id)])
      setPreview({ ...info, filename: doc.filename, text: content.text })
      setError('')
    } catch (e) {
      setError(errorMessage(e))
    }
  }

  async function remove() {
    const doc = target
    setTarget(null)
    try {
      await deleteDocument(doc.id)
      setMessages([`${doc.filename} deleted.`])
      if (preview?.id === doc.id) setPreview(null)
      if (data.items.length === 1 && query.page > 1) setQuery({ ...query, page: query.page - 1 })
      setReload((n) => n + 1)
    } catch (e) {
      setError(errorMessage(e))
    }
  }

  const pages = data ? Math.max(1, Math.ceil(data.total / data.page_size)) : 1
  const filtered = query.file_type || query.status

  return (
    <div className="max-w-5xl space-y-8">
      <header>
        <h1 className="font-serif text-4xl">Knowledge base</h1>
        <p className="mt-2 text-olive-dark">The documents your posts will be written from.</p>
        <AskKnowledge />
        <SemanticSearch />
      </header>

      <label
        onDragOver={(e) => e.preventDefault()}
        onDrop={(e) => { e.preventDefault(); addFiles(e.dataTransfer.files) }}
        className="flex cursor-pointer flex-col items-center gap-2 border-2 border-dashed border-field bg-parchment p-10 text-center transition-colors hover:border-orange focus-within:border-orange"
      >
        <Upload size={28} />
        <span className="font-serif text-2xl">{busy || 'Drop documents here or choose files'}</span>
        <span className="text-olive-dark">PDF, DOCX or TXT, up to {MAX_MB} MB each</span>
        <input type="file" multiple accept=".pdf,.docx,.txt" className="sr-only" disabled={!!busy}
          onChange={(e) => { addFiles(e.target.files); e.target.value = '' }} />
      </label>

      <div role="status" className="space-y-1 text-olive-dark">
        {error && <p className="text-orange-dark">{error}</p>}
        {messages.map((message, index) => <p key={index}>{message}</p>)}
      </div>

      <div className="flex flex-wrap gap-3">
        <select aria-label="Filter by type" className={field} value={query.file_type}
          onChange={(e) => setQuery({ ...query, file_type: e.target.value, page: 1 })}>
          <option value="">All types</option>
          {['pdf', 'docx', 'txt'].map((type) => <option key={type} value={type}>{type.toUpperCase()}</option>)}
        </select>
        <select aria-label="Filter by status" className={field} value={query.status}
          onChange={(e) => setQuery({ ...query, status: e.target.value, page: 1 })}>
          <option value="">All statuses</option>
          {Object.entries(labels).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
        </select>
      </div>

      {!data && !error && <p>Loading documents...</p>}
      {data?.items.length === 0 && (
        <p>{filtered ? 'No documents match these filters.' : 'No documents yet. Add a file to start your library.'}</p>
      )}

      {data?.items.length > 0 && (
        <div className="overflow-x-auto">
          <table className="w-full min-w-[46rem] text-left">
            <thead>
              <tr className="border-b border-ink">
                <th className="py-2">Name</th><th>Size</th><th>Status</th><th>Chunks</th><th>Embeddings</th><th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {data.items.map((doc) => (
                <tr key={doc.id} className="border-b border-line hover:bg-paper">
                  <td className="max-w-xs break-words py-3 pr-3 font-semibold">{doc.filename}</td>
                  <td>{size(doc.size_bytes)}</td>
                  <td className={doc.status === 'failed' ? 'text-orange-dark' : 'text-olive-dark'}>
                    {labels[doc.status]}
                    {doc.error_message && <span className="block max-w-xs">{doc.error_message}</span>}
                  </td>
                  <td>{doc.chunk_count}</td>
                  <td>{doc.chunk_count > 0 ? 'Created' : 'Not created'}</td>
                  <td className="whitespace-nowrap">
                    <button onClick={() => showDetails(doc)} aria-label={`View ${doc.filename}`} className="p-2 hover:text-orange-dark"><Eye size={18} /></button>
                    <button onClick={() => runProcessing(doc)} disabled={!!busy} className={button}>
                      <RefreshCw size={14} className="mr-1 inline" />
                      {doc.chunk_count > 0 ? 'Reprocess' : 'Process'}
                    </button>
                    <button onClick={() => setTarget(doc)} disabled={!!busy} aria-label={`Delete ${doc.filename}`} className="p-2 hover:text-orange-dark disabled:opacity-40"><Trash2 size={18} /></button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <div className="flex items-center gap-3">
        <button className={button} disabled={query.page <= 1} onClick={() => setQuery({ ...query, page: query.page - 1 })}>Previous</button>
        <span>Page {query.page} of {pages}</span>
        <button className={button} disabled={query.page >= pages} onClick={() => setQuery({ ...query, page: query.page + 1 })}>Next</button>
      </div>

      {preview && (
        <section className="space-y-3 border border-line bg-paper p-6">
          <div className="flex items-start justify-between gap-4">
            <h2 className="break-words font-serif text-2xl">{preview.filename}</h2>
            <button className={button} onClick={() => setPreview(null)}>Close</button>
          </div>
          <p className="text-olive-dark">
            {preview.chunk_count} chunks. Model: {preview.embedding_model ?? 'none yet'}
          </p>
          <pre className="max-h-96 overflow-y-auto whitespace-pre-wrap font-sans">
            {preview.text || preview.error_message || 'No text available.'}
          </pre>
        </section>
      )}

      {target && (
        <Modal title="Delete document?" confirmLabel="Delete" onConfirm={remove} onClose={() => setTarget(null)}>
          {target.filename}, its text and its embeddings will be permanently deleted.
        </Modal>
      )}
    </div>
  )
}