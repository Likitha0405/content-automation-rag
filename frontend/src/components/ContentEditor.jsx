import { useEffect, useState } from 'react'
import PostPreview from './PostPreview'
import { updateContent, changeContentStatus } from '../services/contentService'
import { errorMessage } from '../utils/errors'
import { platforms, statuses, label, fullText, postLength } from '../utils/posts'

const field = 'mt-1 w-full rounded border border-field bg-paper px-3 py-2 font-normal'
const button = 'rounded border border-ink px-4 py-2 hover:bg-parchment disabled:opacity-40'
const actionLabels = { submit: 'Submit for approval', approve: 'Approve', reject: 'Reject', archive: 'Archive' }

export default function ContentEditor({ item, onChange, onClose, onDelete, onDirty }) {
  const initial = {
    title: item.title, content: item.content,
    call_to_action: item.call_to_action, hashtags: item.hashtags.join(' '),
  }
  const [form, setForm] = useState(initial)
  const [reason, setReason] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const canEdit = item.actions.includes('edit')
  const dirty = Object.keys(initial).some((key) => form[key] !== initial[key])
  const length = postLength(item.platform, fullText(form.content, form.call_to_action, form.hashtags))
  const tooLong = length > item.character_limit

  useEffect(() => {
    onDirty(dirty)
    if (!dirty) return
    const warn = (event) => event.preventDefault() // browser asks before leaving or refreshing
    window.addEventListener('beforeunload', warn)
    return () => window.removeEventListener('beforeunload', warn)
  }, [dirty])

  const set = (key) => (event) => setForm({ ...form, [key]: event.target.value })

  async function run(task, message) {
    setBusy(true)
    setError('')
    try {
      onChange(await task(), message)
    } catch (e) {
      setError(errorMessage(e))
    } finally {
      setBusy(false)
    }
  }

  const save = () =>
    run(() => updateContent(item.id, { ...form, hashtags: form.hashtags.split(/\s+/).filter(Boolean) }), 'Changes saved.')

  function act(action) {
    if (action === 'reject' && reason.trim().length < 3) {
      setError('Enter a reason before rejecting.')
      return
    }
    run(() => changeContentStatus(item.id, action, action === 'reject' ? { reason } : undefined),
      `${actionLabels[action]}: done.`)
  }

  return (
    <section className="space-y-4 border border-ink bg-paper p-6">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h2 className="font-serif text-2xl">{item.title}</h2>
          <p className="text-olive-dark">
            {platforms[item.platform]}, {label(item.content_type).toLowerCase()}, {statuses[item.status]}. By {item.author || 'unknown'}.
          </p>
          {item.reviewed_at && (
            <p className="text-olive-dark">
              Reviewed by {item.reviewer} on {new Date(item.reviewed_at).toLocaleString('en-IN')}
            </p>
          )}
          {item.rejection_reason && <p className="text-orange-dark">Rejected: {item.rejection_reason}</p>}
        </div>
        <button className={button} onClick={onClose}>Close</button>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="space-y-3">
          <label className="block font-semibold">Title
            <input className={field} value={form.title} onChange={set('title')} readOnly={!canEdit} maxLength={200} />
          </label>
          <label className="block font-semibold">Post text (caption)
            <textarea className={field} rows={8} value={form.content} onChange={set('content')} readOnly={!canEdit} />
          </label>
          <label className="block font-semibold">Call-to-action
            <input className={field} value={form.call_to_action} onChange={set('call_to_action')} readOnly={!canEdit} maxLength={500} />
          </label>
          <label className="block font-semibold">Hashtags
            <input className={field} value={form.hashtags} onChange={set('hashtags')} readOnly={!canEdit} />
          </label>
          <p className={tooLong ? 'text-orange-dark' : 'text-olive-dark'}>{length} of {item.character_limit} characters</p>
          {canEdit && item.status === 'approved' && (
            <p className="text-orange-dark">Saving changes removes the approval.</p>
          )}
        </div>
        <PostPreview platform={item.platform} title={form.title} content={form.content}
          callToAction={form.call_to_action} hashtags={form.hashtags} />
      </div>

      {item.original_content && (
        <details>
          <summary className="cursor-pointer text-orange-dark">Compare with the original AI text</summary>
          <p className="mt-2 whitespace-pre-wrap">{item.original_content}</p>
        </details>
      )}
      <p className="text-olive-dark">
        Sources: {[...new Set(item.sources.map((s) => s.document_name))].join(', ') || 'none'}
      </p>

      {item.actions.includes('reject') && (
        <label className="block font-semibold">Rejection reason
          <input className={field} value={reason} onChange={(e) => setReason(e.target.value)} maxLength={500} />
        </label>
      )}
      <p role="alert" className="text-orange-dark">{error}</p>

      <div className="flex flex-wrap gap-3">
        {canEdit && (
          <>
            <button className="rounded bg-orange-dark px-4 py-2 font-semibold text-white disabled:opacity-40"
              disabled={busy || !dirty || tooLong || !form.content.trim()} onClick={save}>Save changes</button>
            <button className={button} disabled={!dirty} onClick={() => setForm(initial)}>Cancel edits</button>
          </>
        )}
        {Object.keys(actionLabels).filter((a) => item.actions.includes(a)).map((action) => (
          <button key={action} className={button} disabled={busy || dirty} onClick={() => act(action)}>
            {actionLabels[action]}
          </button>
        ))}
        {item.actions.includes('delete') && (
          <button className={button} disabled={busy} onClick={() => onDelete(item)}>Delete</button>
        )}
      </div>
    </section>
  )
}