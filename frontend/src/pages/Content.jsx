import { useEffect, useState } from 'react'
import ContentEditor from '../components/ContentEditor'
import Modal from '../components/ui/Modal'
import { listContent, deleteContent } from '../services/contentService'
import { errorMessage } from '../utils/errors'
import { platforms, statuses, label } from '../utils/posts'

const field = 'rounded border border-field bg-paper px-3 py-2'
const button = 'rounded border border-ink px-4 py-2 hover:bg-parchment disabled:opacity-40'
const types = ['educational_post', 'promotional_post', 'product_description', 'brand_story', 'announcement', 'faq_post']
const empty = { search: '', platform: '', status: '', content_type: '', sort: 'updated', page: 1 }

export default function Content() {
  const [query, setQuery] = useState(empty)
  const [data, setData] = useState(null)
  const [reload, setReload] = useState(0)
  const [selected, setSelected] = useState(null)
  const [dirty, setDirty] = useState(false)
  const [confirm, setConfirm] = useState(null)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true
    const timer = setTimeout(() => {
      const params = Object.fromEntries(Object.entries(query).filter(([, value]) => value !== ''))
      listContent(params)
        .then((result) => { if (active) { setData(result); setError('') } })
        .catch((e) => { if (active) setError(errorMessage(e)) })
    }, 300)
    return () => { active = false; clearTimeout(timer) }
  }, [query, reload])

  const filter = (key) => (event) => setQuery({ ...query, [key]: event.target.value, page: 1 })

  function guard(action) {
    if (dirty) setConfirm({ title: 'Discard changes?', text: 'Your edits are not saved.', label: 'Discard', action })
    else action()
  }

  function open(item) {
    guard(() => { setSelected(item); setDirty(false); setMessage('') })
  }

  function changed(item, text) {
    setSelected(item)
    setDirty(false)
    setMessage(text)
    setReload((n) => n + 1)
  }

  function askDelete(item) {
    setConfirm({
      title: 'Delete content?', text: `"${item.title}" will be permanently deleted.`, label: 'Delete',
      action: async () => {
        try {
          await deleteContent(item.id)
          setSelected(null)
          setDirty(false)
          setMessage('Content deleted.')
          setQuery((q) => ({ ...q, page: 1 }))
          setReload((n) => n + 1)
        } catch (e) {
          setError(errorMessage(e))
        }
      },
    })
  }

  const counts = data?.counts ?? {}
  const total = Object.values(counts).reduce((a, b) => a + b, 0)
  const pages = data ? Math.max(1, Math.ceil(data.total / data.page_size)) : 1
  const filtered = query.search || query.platform || query.status || query.content_type

  return (
    <div className="max-w-6xl space-y-6">
      <h1 className="font-serif text-4xl">Content</h1>

      <dl className="grid grid-cols-3 gap-4 border-y border-line py-4 md:grid-cols-6">
        {[['Total', total], ...Object.entries(statuses).map(([key, name]) => [name, counts[key] ?? 0])].map(([name, value]) => (
          <div key={name}>
            <dt className="text-olive-dark">{name}</dt>
            <dd className="text-3xl font-bold">{value}</dd>
          </div>
        ))}
      </dl>

      <div className="flex flex-wrap gap-3">
        <input aria-label="Search content" placeholder="Search title or text" className={`${field} min-w-48 flex-1`}
          value={query.search} onChange={filter('search')} maxLength={100} />
        {[['platform', 'All platforms', platforms], ['status', 'All statuses', statuses],
          ['content_type', 'All types', Object.fromEntries(types.map((t) => [t, label(t)]))]].map(([key, all, options]) => (
          <select key={key} aria-label={all} className={field} value={query[key]} onChange={filter(key)}>
            <option value="">{all}</option>
            {Object.entries(options).map(([value, name]) => <option key={value} value={value}>{name}</option>)}
          </select>
        ))}
        <select aria-label="Sort" className={field} value={query.sort} onChange={filter('sort')}>
          <option value="updated">Recently updated</option>
          <option value="created">Newest created</option>
        </select>
        <button className={button} onClick={() => setQuery(empty)}>Clear</button>
      </div>

      <p role="status" className="text-olive-dark">{message}</p>
      {error && <p className="text-orange-dark">{error}</p>}
      {!data && !error && <p>Loading content...</p>}
      {data?.items.length === 0 && (
        <p>{filtered ? 'No content matches your search.' : 'No content yet. Posts saved from the Studio appear here.'}</p>
      )}

      {selected && (
        <ContentEditor key={`${selected.id}-${selected.updated_at}`} item={selected} onChange={changed}
          onDirty={setDirty} onDelete={askDelete}
          onClose={() => guard(() => { setSelected(null); setDirty(false) })} />
      )}

      <ul className="space-y-3">
        {data?.items.map((item) => (
          <li key={item.id} className="flex flex-wrap items-center justify-between gap-3 border border-line bg-paper p-4">
            <div className="min-w-0 flex-1">
              <p className="break-words font-serif text-xl">{item.title}</p>
              <p className="text-olive-dark">
                {platforms[item.platform]}, {label(item.content_type).toLowerCase()}, {statuses[item.status]}
              </p>
              <p className="text-olive-dark">
                Created {new Date(item.created_at).toLocaleDateString('en-IN')}, updated {new Date(item.updated_at).toLocaleString('en-IN')}
              </p>
            </div>
            <button className={button} onClick={() => open(item)}>Open</button>
          </li>
        ))}
      </ul>

      <div className="flex items-center gap-3">
        <button className={button} disabled={query.page <= 1} onClick={() => setQuery({ ...query, page: query.page - 1 })}>Previous</button>
        <span>Page {query.page} of {pages}</span>
        <button className={button} disabled={query.page >= pages} onClick={() => setQuery({ ...query, page: query.page + 1 })}>Next</button>
      </div>

      {confirm && (
        <Modal title={confirm.title} confirmLabel={confirm.label} onClose={() => setConfirm(null)}
          onConfirm={() => { confirm.action(); setConfirm(null) }}>
          {confirm.text}
        </Modal>
      )}
    </div>
  )
}