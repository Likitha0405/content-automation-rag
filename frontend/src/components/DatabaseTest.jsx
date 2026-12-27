import { useEffect, useState } from 'react'
import { listRecords, createRecord } from '../services/testRecordService'

function explain(error) {
  return error.response?.data?.message ?? 'Cannot reach the backend. Check that it is running.'
}

export default function DatabaseTest() {
  const [records, setRecords] = useState([])
  const [text, setText] = useState('')
  const [busy, setBusy] = useState(true)
  const [notice, setNotice] = useState('')

  useEffect(() => {
    listRecords()
      .then(setRecords)
      .catch((error) => setNotice(explain(error)))
      .finally(() => setBusy(false))
  }, [])

  async function handleSubmit(event) {
    event.preventDefault()
    setBusy(true)
    setNotice('')
    try {
      const saved = await createRecord(text)
      setRecords(await listRecords()) // read it back from the database
      setText('')
      setNotice(`Saved record ${saved.id}.`)
    } catch (error) {
      setNotice(explain(error))
    } finally {
      setBusy(false)
    }
  }

  return (
    <section className="space-y-4">
      <h2 className="font-serif text-2xl">Database test</h2>
      <form onSubmit={handleSubmit} className="flex gap-3">
        <input
          aria-label="Test message"
          value={text}
          onChange={(e) => setText(e.target.value)}
          className="min-w-0 flex-1 rounded border border-field bg-paper px-3 py-2"
        />
        <button disabled={busy} className="rounded bg-orange-dark px-4 py-2 text-white disabled:opacity-50">
          {busy ? 'Working...' : 'Save'}
        </button>
      </form>
      <p role="status" className="text-olive-dark">{notice}</p>
      <ul>
        {records.map((record) => (
          <li key={record.id} className="border-b border-line py-2">
            {record.message}
            <span className="ml-3 text-olive-dark">{new Date(record.created_at).toLocaleString('en-IN')}</span>
          </li>
        ))}
      </ul>
    </section>
  )
}