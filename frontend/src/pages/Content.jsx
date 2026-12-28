import { useState } from 'react'
import { useAuth } from '../context/AuthContext'

const samples = [
  { id: 1, platform: 'Instagram', status: 'Draft', text: 'New year offer announcement' },
  { id: 2, platform: 'LinkedIn', status: 'Pending approval', text: 'How our product is made' },
  { id: 3, platform: 'Facebook', status: 'Published', text: 'Customer story: first 100 days' },
]

export default function Content() {
  const { user } = useAuth()
  const canWrite = user.permissions.includes('content:write')
  const [posts, setPosts] = useState(samples)
  const [status, setStatus] = useState('All')
  const [search, setSearch] = useState('')
  const [editingId, setEditingId] = useState(null)

  const statuses = canWrite ? ['All', 'Draft', 'Pending approval', 'Published'] : ['All', 'Published']

  const visible = posts.filter(
    (post) =>
      (canWrite || post.status === 'Published') &&
      (status === 'All' || post.status === status) &&
      `${post.text} ${post.platform}`.toLowerCase().includes(search.toLowerCase())
  )

  function update(id, text) {
    setPosts(posts.map((post) => (post.id === id ? { ...post, text } : post)))
  }

  return (
    <div className="max-w-4xl space-y-6">
      <header>
        <h1 className="font-serif text-4xl">Content</h1>
        <p className="mt-2 text-olive-dark">
          Sample posts. {canWrite ? 'Edits are lost when you leave this page.' : 'You have read-only access.'}
        </p>
      </header>

      <div className="flex flex-wrap gap-2">
        {statuses.map((item) => (
          <button
            key={item}
            onClick={() => setStatus(item)}
            aria-pressed={status === item}
            className={`rounded border px-4 py-2 ${status === item ? 'border-ink bg-ink text-white' : 'border-line hover:bg-parchment'}`}
          >
            {item}
          </button>
        ))}
        <input
          aria-label="Search posts"
          placeholder="Search text or platform"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="min-w-48 flex-1 rounded border border-field bg-paper px-3 py-2"
        />
      </div>

      {visible.length === 0 && <p>No posts match. Clear the search or choose All.</p>}

      {visible.map((post) => (
        <article key={post.id} className="border border-line bg-paper p-5">
          <p className="text-olive-dark">{post.platform}, {post.status}</p>
          {canWrite && editingId === post.id ? (
            <textarea
              aria-label="Post text"
              value={post.text}
              onChange={(e) => update(post.id, e.target.value)}
              className="my-3 w-full rounded border border-field p-3"
            />
          ) : (
            <p className="my-3 font-serif text-2xl">{post.text}</p>
          )}
          {canWrite && (
            <button onClick={() => setEditingId(editingId === post.id ? null : post.id)} className="text-orange-dark underline">
              {editingId === post.id ? 'Done editing' : 'Edit'}
            </button>
          )}
        </article>
      ))}
    </div>
  )
}