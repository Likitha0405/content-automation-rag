import { BarChart, Bar, LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts'
import { engagement } from '../utils/sampleData'

const totals = [['Likes', 1240], ['Comments', 186], ['Views', 9820]]
const platforms = [
  { name: 'Instagram', total: 180 },
  { name: 'Facebook', total: 120 },
  { name: 'LinkedIn', total: 88 },
]
const recentPosts = [
  { title: 'Customer story: first 100 days', likes: 96, comments: 14, views: 820 },
  { title: 'Meet the team', likes: 74, comments: 9, views: 610 },
]

export default function Analytics() {
  return (
    <div className="max-w-5xl space-y-10">
      <header>
        <h1 className="font-serif text-4xl">Analytics</h1>
        <p className="mt-2 text-olive-dark">Demonstration data, not from any social account.</p>
      </header>

      <dl className="grid grid-cols-3 gap-4 border-y border-line py-6">
        {totals.map(([label, value]) => (
          <div key={label}>
            <dt className="text-olive-dark">{label}</dt>
            <dd className="text-3xl font-bold md:text-5xl">{value.toLocaleString('en-IN')}</dd>
          </div>
        ))}
      </dl>

      <section>
        <h2 className="mb-4 font-serif text-2xl">Engagement this week</h2>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={engagement} margin={{ top: 8, right: 20 }}>
              <XAxis dataKey="day" />
              <YAxis width={40} />
              <Tooltip />
              <Line dataKey="total" name="Engagements" stroke="#C45B35" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </section>

      <section>
        <h2 className="mb-4 font-serif text-2xl">By platform</h2>
        <div className="h-56">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={platforms}>
              <XAxis dataKey="name" />
              <YAxis width={40} />
              <Tooltip />
              <Bar dataKey="total" name="Engagements" fill="#777D5B" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </section>

      <section className="overflow-x-auto">
        <h2 className="mb-3 font-serif text-2xl">Recent posts</h2>
        <table className="w-full min-w-[28rem] text-left">
          <thead>
            <tr className="border-b border-ink">
              <th className="py-2">Post</th><th>Likes</th><th>Comments</th><th>Views</th>
            </tr>
          </thead>
          <tbody>
            {recentPosts.map((post) => (
              <tr key={post.title} className="border-b border-line">
                <td className="py-3">{post.title}</td>
                <td>{post.likes}</td><td>{post.comments}</td><td>{post.views}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </div>
  )
}