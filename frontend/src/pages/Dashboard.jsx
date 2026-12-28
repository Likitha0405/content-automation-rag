import { Link } from 'react-router-dom'
import { BarChart, Bar, XAxis, Tooltip, ResponsiveContainer } from 'recharts'
import { stats, engagement, recent, upcoming, documents } from '../utils/sampleData'
import { useAuth } from '../context/AuthContext'

function Section({ title, children }) {
  return (
    <section>
      <h2 className="mb-3 border-b border-ink pb-2 font-serif text-2xl">{title}</h2>
      {children}
    </section>
  )
}

function List({ items }) {
  return (
    <ul>
      {items.map((item) => (
        <li key={item.title} className="border-b border-line py-3">
          <p className="font-semibold">{item.title}</p>
          <p className="text-olive-dark">{item.detail}</p>
        </li>
      ))}
    </ul>
  )
}

export default function Dashboard() {
  const { user } = useAuth()
  const canWrite = user.permissions.includes('content:write')
  const visiblePosts = recent.filter((p) => canWrite || p.status === 'Published')

  return (
    <div className="max-w-6xl space-y-10">
      <header>
        <h1 className="font-serif text-4xl md:text-5xl">
          {canWrite ? 'What will you publish next?' : 'What has been published'}
        </h1>
        <p className="mt-3 text-olive-dark">All figures and posts on this page are sample data.</p>
        {canWrite && (
          <div className="mt-5 flex flex-wrap gap-3">
            <Link to="/generate" className="rounded bg-orange-dark px-5 py-2.5 font-semibold text-white hover:bg-ink">
              Write a post
            </Link>
            <Link to="/knowledge" className="rounded border border-ink px-5 py-2.5 font-semibold hover:bg-parchment">
              Add a document
            </Link>
          </div>
        )}
      </header>

      <dl className="grid grid-cols-2 gap-6 border-y border-line py-6 lg:grid-cols-4">
        {stats.map((stat) => (
          <div key={stat.label}>
            <dt className="text-olive-dark">{stat.label}</dt>
            <dd className="text-4xl font-bold">{stat.value}</dd>
          </div>
        ))}
      </dl>

      <div className="grid gap-10 lg:grid-cols-[3fr_2fr]">
        <Section title="Engagement this week">
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={engagement}>
                <XAxis dataKey="day" tickLine={false} />
                <Tooltip />
                <Bar dataKey="total" name="Engagements" fill="#777D5B" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Section>

        {canWrite && (
          <Section title="Coming up">
            <List items={upcoming.map((p) => ({ title: p.title, detail: `${p.date}, ${p.platform}` }))} />
          </Section>
        )}

        <Section title="Recent content">
          <List items={visiblePosts.map((p) => ({ title: p.title, detail: `${p.platform}, ${p.status}` }))} />
        </Section>

        {canWrite && (
          <Section title="Knowledge base">
            <List items={documents.map((d) => ({ title: d.name, detail: d.note }))} />
          </Section>
        )}
      </div>
    </div>
  )
}