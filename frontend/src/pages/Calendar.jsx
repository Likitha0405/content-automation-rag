import { useState } from 'react'
import Input from '../components/ui/Input'
import Button from '../components/ui/Button'

const samples = [
  { date: '2026-12-29', time: '10:00', title: 'Year in review', status: 'Sample: scheduled' },
  { date: '2026-12-31', time: '18:00', title: 'New year greeting', status: 'Sample: scheduled' },
]
const weekdays = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']
const pad = (n) => String(n).padStart(2, '0')

export default function Calendar() {
  const today = new Date()
  const [view, setView] = useState(new Date(today.getFullYear(), today.getMonth(), 1))
  const [posts, setPosts] = useState(samples)
  const [message, setMessage] = useState('')

  const year = view.getFullYear()
  const month = view.getMonth()
  const blanks = new Date(year, month, 1).getDay()
  const days = new Date(year, month + 1, 0).getDate()

  function move(step) {
    setView(new Date(year, month + step, 1))
  }

  function handleSubmit(event) {
    event.preventDefault()
    const post = Object.fromEntries(new FormData(event.target))
    setPosts([...posts, { ...post, status: 'Not saved' }])
    const [y, m] = post.date.split('-').map(Number)
    setView(new Date(y, m - 1, 1))
    setMessage('Added to this screen only. Scheduling is not connected yet.')
    event.target.reset()
  }

  return (
    <div className="space-y-8">
      <header className="flex flex-wrap items-center justify-between gap-4">
        <h1 className="font-serif text-4xl">
          {view.toLocaleString('en-GB', { month: 'long', year: 'numeric' })}
        </h1>
        <div className="flex gap-2">
          <button onClick={() => move(-1)} className="rounded border border-ink px-4 py-2 hover:bg-parchment">Previous</button>
          <button onClick={() => move(1)} className="rounded border border-ink px-4 py-2 hover:bg-parchment">Next</button>
        </div>
      </header>

      <div className="overflow-x-auto">
        <div className="grid min-w-[40rem] grid-cols-7 border-l border-t border-line">
          {weekdays.map((day) => (
            <div key={day} className="border-b border-r border-line bg-parchment p-2 font-semibold">{day}</div>
          ))}
          {Array.from({ length: blanks }, (_, i) => (
            <div key={`blank-${i}`} className="border-b border-r border-line" />
          ))}
          {Array.from({ length: days }, (_, i) => {
            const date = `${year}-${pad(month + 1)}-${pad(i + 1)}`
            return (
              <div key={date} className="min-h-24 border-b border-r border-line p-2">
                <span>{i + 1}</span>
                {posts.filter((p) => p.date === date).map((p, index) => (
                  <p key={index} className="mt-1 border-l-2 border-orange bg-paper p-1">
                    {p.time} {p.title}
                    <span className="block text-olive-dark">{p.status}</span>
                  </p>
                ))}
              </div>
            )
          })}
        </div>
      </div>

      <form onSubmit={handleSubmit} className="max-w-md space-y-4">
        <h2 className="font-serif text-2xl">Schedule a post</h2>
        <Input id="title" label="Post title" />
        <Input id="date" label="Date" type="date" />
        <Input id="time" label="Time" type="time" />
        <Button type="submit">Add to calendar</Button>
        <p role="status" className="text-olive-dark">{message}</p>
      </form>
    </div>
  )
}