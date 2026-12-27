import { useState } from 'react'
import Input from '../components/ui/Input'
import Button from '../components/ui/Button'
import { sampleDraft } from '../utils/sampleData'

const field = 'w-full rounded border border-field bg-paper px-3 py-2'

function Select({ label, options }) {
  return (
    <label className="block font-semibold">
      {label}
      <select className={`${field} mt-1 font-normal`}>
        {options.map((option) => <option key={option}>{option}</option>)}
      </select>
    </label>
  )
}

export default function Studio() {
  const [draft, setDraft] = useState(null)
  const [editing, setEditing] = useState(false)
  const [message, setMessage] = useState('')

  function handleGenerate(event) {
    event.preventDefault()
    setDraft(sampleDraft)
    setEditing(false)
    setMessage('This is a fixed sample. AI generation is not connected yet.')
  }

  return (
    <div className="grid gap-8 xl:grid-cols-[20rem_1fr]">
      <form onSubmit={handleGenerate} className="space-y-4">
        <h1 className="font-serif text-4xl">Studio</h1>
        <Input id="topic" label="Topic" />
        <label className="block font-semibold">
          Description
          <textarea rows={3} className={`${field} mt-1 font-normal`} />
        </label>
        <Input id="audience" label="Target audience" />
        <Select label="Platform" options={['Instagram', 'Facebook', 'LinkedIn', 'X', 'YouTube']} />
        <Select label="Tone" options={['Friendly', 'Professional', 'Playful', 'Informative']} />
        <Select label="Content type" options={['Caption', 'Content ideas', 'Call to action', 'Video description']} />
        <Button type="submit">Generate content</Button>
      </form>

      <section className="border border-line bg-paper p-6 shadow-sm md:p-10">
        {!draft ? (
          <p className="text-olive-dark">Your draft will appear here. Enter a topic and select Generate content.</p>
        ) : (
          <div className="grid gap-8 lg:grid-cols-[1fr_14rem]">
            <article className="space-y-5">
              <h2 className="font-serif text-3xl">{draft.title}</h2>
              {editing ? (
                <textarea
                  aria-label="Caption"
                  rows={6}
                  className={field}
                  value={draft.caption}
                  onChange={(e) => setDraft({ ...draft, caption: e.target.value })}
                />
              ) : (
                <p className="text-lg leading-relaxed">{draft.caption}</p>
              )}
              <p className="text-orange-dark">{draft.hashtags}</p>
              <p className="font-semibold">{draft.callToAction}</p>
              <div className="flex gap-3">
                <button onClick={() => setEditing(!editing)} className="rounded border border-ink px-5 py-2 hover:bg-parchment">
                  {editing ? 'Done editing' : 'Edit caption'}
                </button>
                <button
                  onClick={() => setMessage('Saving is not connected yet. Nothing was saved.')}
                  className="rounded bg-ink px-5 py-2 text-white hover:bg-orange-dark"
                >
                  Save draft
                </button>
              </div>
            </article>

            <aside className="border-t border-line pt-4 lg:border-l lg:border-t-0 lg:pl-5 lg:pt-0">
              <h3 className="mb-3 font-serif text-xl">Sample sources</h3>
              <ol className="space-y-3 text-olive-dark">
                {draft.sources.map((source, index) => (
                  <li key={source}>[{index + 1}] {source}</li>
                ))}
              </ol>
            </aside>
          </div>
        )}
        <p role="status" className="mt-6 text-olive-dark">{message}</p>
      </section>
    </div>
  )
}
