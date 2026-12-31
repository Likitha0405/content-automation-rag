import { useEffect, useState } from 'react'
import { generateContent, saveDraft, listDrafts } from '../services/contentService'
import { listDocuments } from '../services/documentService'
import { errorMessage } from '../utils/errors'

const field = 'mt-1 w-full rounded border border-field bg-paper px-3 py-2 font-normal'
const button = 'rounded border border-ink px-4 py-2 hover:bg-parchment disabled:opacity-40'
const platforms = { instagram: 'Instagram', facebook: 'Facebook', linkedin: 'LinkedIn', x: 'X' }
const objectives = ['brand_awareness', 'product_promotion', 'educational', 'engagement', 'product_announcement', 'informational']
const tones = ['friendly', 'professional', 'informative', 'creative', 'conversational', 'persuasive']
const types = ['educational_post', 'promotional_post', 'product_description', 'brand_story', 'announcement', 'faq_post']
const label = (value) => (value.charAt(0).toUpperCase() + value.slice(1)).replaceAll('_', ' ')

const fullText = (item) =>
  [item.content, item.call_to_action, item.hashtags].map((part) => part.trim()).filter(Boolean).join('\n\n')

// X counts links as 23 and many symbols as 2
function postLength(platform, text) {
  if (platform !== 'x') return [...text].length
  return [...text.replace(/https?:\/\/\S+/g, 'x'.repeat(23))].reduce((total, char) => {
    const code = char.codePointAt(0)
    const light = code <= 4351 || (code >= 8192 && code <= 8205) || (code >= 8208 && code <= 8223) || (code >= 8242 && code <= 8247)
    return total + (light ? 1 : 2)
  }, 0)
}

function Select({ name, title, options }) {
  return (
    <label className="block font-semibold">
      {title}
      <select name={name} className={field}>
        {options.map((value) => <option key={value} value={value}>{platforms[value] ?? label(value)}</option>)}
      </select>
    </label>
  )
}

export default function Studio() {
  const [documents, setDocuments] = useState([])
  const [result, setResult] = useState(null)
  const [items, setItems] = useState([])
  const [request, setRequest] = useState(null)
  const [drafts, setDrafts] = useState([])
  const [busy, setBusy] = useState(false)
  const [message, setMessage] = useState('')

  const loadDrafts = () => listDrafts().then((data) => setDrafts(data.items)).catch((e) => setMessage(errorMessage(e)))

  useEffect(() => {
    listDocuments({ status: 'ready', page_size: 50 }).then((data) => setDocuments(data.items)).catch(() => {})
    loadDrafts()
  }, [])

  async function generate(data) {
    setBusy(true)
    setMessage('')
    try {
      const reply = await generateContent(data)
      setRequest(data)
      setResult(reply)
      setItems(reply.generated_content.map((item) => ({ ...item, hashtags: item.hashtags.join(' '), saved: false })))
      setMessage(reply.message)
    } catch (e) {
      setMessage(errorMessage(e))
    } finally {
      setBusy(false)
    }
  }

  function handleSubmit(event) {
    event.preventDefault()
    const data = Object.fromEntries(new FormData(event.target))
    generate({ ...data, document_id: data.document_id ? Number(data.document_id) : null, variations: Number(data.variations) })
  }

  function edit(index, key, value) {
    setItems(items.map((item, i) => (i === index ? { ...item, [key]: value, saved: false } : item)))
  }

  async function copy(item) {
    try {
      await navigator.clipboard.writeText(fullText(item))
      setMessage('Copied.')
    } catch {
      setMessage('Could not copy. Select the text and copy it yourself.')
    }
  }

  async function save(index) {
    const item = items[index]
    setBusy(true)
    try {
      const { platform, topic, objective, audience, tone, content_type } = request
      await saveDraft({
        platform, topic, objective, audience, tone, content_type,
        headline: item.headline, content: item.content, call_to_action: item.call_to_action,
        hashtags: item.hashtags.split(/\s+/).filter(Boolean),
        source_chunk_ids: result.sources.map((source) => source.chunk_id),
        original_content: result.generated_content[index].content,
      })
      setItems(items.map((other, i) => (i === index ? { ...other, saved: true } : other)))
      setMessage('Saved as a draft. Nothing has been published.')
      loadDrafts()
    } catch (e) {
      setMessage(errorMessage(e))
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="grid gap-8 xl:grid-cols-[20rem_1fr]">
      <form onSubmit={handleSubmit} className="space-y-4">
        <h1 className="font-serif text-4xl">Studio</h1>
        <Select name="platform" title="Platform" options={Object.keys(platforms)} />
        <label className="block font-semibold">
          Topic
          <input name="topic" required minLength={3} maxLength={200} className={field} />
        </label>
        <Select name="objective" title="Objective" options={objectives} />
        <label className="block font-semibold">
          Target audience
          <input name="audience" maxLength={200} className={field} />
        </label>
        <Select name="tone" title="Tone" options={tones} />
        <Select name="content_type" title="Content type" options={types} />
        <label className="block font-semibold">
          Additional instructions
          <textarea name="instructions" rows={3} maxLength={500} className={field} />
        </label>
        <label className="block font-semibold">
          Knowledge source
          <select name="document_id" className={field}>
            <option value="">All my documents</option>
            {documents.map((doc) => <option key={doc.id} value={doc.id}>{doc.filename}</option>)}
          </select>
        </label>
        <Select name="variations" title="Versions" options={['1', '2', '3']} />
        <button disabled={busy} className="w-full rounded bg-orange-dark px-5 py-2.5 font-semibold text-white hover:bg-ink disabled:opacity-50">
          {busy ? 'Working...' : 'Generate content'}
        </button>
      </form>

      <div className="min-w-0 space-y-6">
        <p role="status" className="text-orange-dark">{message}</p>
        {!result && !busy && <p className="text-olive-dark">Your drafts will appear here. Fill in the brief and select Generate content.</p>}

        {items.map((item, index) => {
          const length = postLength(request.platform, fullText(item))
          return (
            <article key={index} className="space-y-3 border border-line bg-paper p-6 shadow-sm">
              <p className="text-olive-dark">Version {index + 1} for {platforms[request.platform]}, {label(request.content_type).toLowerCase()}</p>
              <input aria-label="Headline" value={item.headline} maxLength={200}
                onChange={(e) => edit(index, 'headline', e.target.value)} className={`${field} font-serif text-2xl`} />
              <textarea aria-label="Post text" rows={7} value={item.content}
                onChange={(e) => edit(index, 'content', e.target.value)} className={field} />
              <label className="block font-semibold">
                Call-to-action
                <input value={item.call_to_action} maxLength={500}
                  onChange={(e) => edit(index, 'call_to_action', e.target.value)} className={field} />
              </label>
              <label className="block font-semibold">
                Hashtags
                <input value={item.hashtags} onChange={(e) => edit(index, 'hashtags', e.target.value)} className={field} />
              </label>
              <p className={length > result.character_limit ? 'text-orange-dark' : 'text-olive-dark'}>
                {length} of {result.character_limit} characters (headline not included)
              </p>
              {item.warnings.map((warning) => <p key={warning} className="text-orange-dark">{warning}</p>)}
              <div className="flex flex-wrap gap-3">
                <button className={button} onClick={() => copy(item)}>Copy</button>
                <button className={button} disabled={busy || item.saved || length > result.character_limit} onClick={() => save(index)}>
                  {item.saved ? 'Saved' : 'Save as draft'}
                </button>
              </div>
            </article>
          )
        })}

        {items.length > 0 && (
          <>
            <button className={button} disabled={busy} onClick={() => generate(request)}>Regenerate (replaces unsaved text)</button>
            <section className="border-t border-line pt-4">
              <h2 className="font-serif text-xl">Passages used</h2>
              <ul className="text-olive-dark">
                {result.sources.map((source) => (
                  <li key={source.chunk_id}>
                    [{source.number}] {source.document_name}{source.page_number ? `, page ${source.page_number}` : ''}
                  </li>
                ))}
              </ul>
            </section>
          </>
        )}

        {drafts.length > 0 && (
          <section className="border-t border-ink pt-4">
            <h2 className="font-serif text-2xl">Recent drafts</h2>
            <ul>
              {drafts.map((draft) => (
                <li key={draft.id} className="border-b border-line py-3">
                  <p className="font-semibold">{draft.headline || draft.topic}</p>
                  <p className="text-olive-dark">{platforms[draft.platform]}, {draft.status}</p>
                </li>
              ))}
            </ul>
          </section>
        )}
      </div>
    </div>
  )
}