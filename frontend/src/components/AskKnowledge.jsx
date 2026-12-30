import { useState } from 'react'
import { askQuestion } from '../services/aiService'
import { errorMessage } from '../utils/errors'

export default function AskKnowledge() {
  const [question, setQuestion] = useState('')
  const [turns, setTurns] = useState([])
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  async function handleSubmit(event) {
    event.preventDefault()
    setBusy(true)
    setError('')
    try {
      const reply = await askQuestion(question)
      setTurns((current) => [reply, ...current])
      setQuestion('')
    } catch (e) {
      setError(errorMessage(e))
    } finally {
      setBusy(false)
    }
  }

  return (
    <section className="space-y-4 border-y border-line py-6">
      <h2 className="font-serif text-2xl">Ask your knowledge base</h2>
      <p className="text-olive-dark">Each question is answered on its own, using only your documents.</p>

      <form onSubmit={handleSubmit} className="flex flex-wrap gap-3">
        <input
          aria-label="Your question"
          placeholder="What is our brand voice?"
          required
          minLength={3}
          maxLength={500}
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          className="min-w-52 flex-1 rounded border border-field bg-paper px-3 py-2"
        />
        <button disabled={busy} className="rounded bg-orange-dark px-5 py-2 font-semibold text-white hover:bg-ink disabled:opacity-50">
          {busy ? 'Thinking...' : 'Send'}
        </button>
      </form>

      <p role="status" className="text-orange-dark">{error}</p>
      {turns.length === 0 && !busy && <p>No questions yet. Ask about your products, audience or brand voice.</p>}

      {turns.map((turn, index) => (
        <article key={turns.length - index} className="border border-line bg-paper p-5">
          <p className="font-semibold">{turn.question}</p>
          <p className="mt-3 whitespace-pre-wrap text-lg leading-relaxed">{turn.answer}</p>
          {turn.sources.length > 0 && (
            <div className="mt-4 border-t border-line pt-3">
              <h3 className="font-serif text-lg">Sources</h3>
              <ul className="text-olive-dark">
                {turn.sources.map((source) => (
                  <li key={source.chunk_id}>
                    [{source.number}] {source.document_name}
                    {source.page_number ? `, page ${source.page_number}` : ''} (distance {source.relevance})
                  </li>
                ))}
              </ul>
            </div>
          )}
        </article>
      ))}

      {turns.length > 0 && (
        <button onClick={() => setTurns([])} className="rounded border border-ink px-4 py-2 hover:bg-parchment">
          Clear conversation
        </button>
      )}
    </section>
  )
}