import { useEffect, useState } from 'react'
import Input from '../components/ui/Input'
import Modal from '../components/ui/Modal'
import { useAuth } from '../context/AuthContext'
import { listUsers, createUser, renameUser, changeRole, changeStatus } from '../services/userService'
import { errorMessage } from '../utils/errors'

const roles = ['admin', 'editor', 'viewer']
const field = 'rounded border border-field bg-paper px-3 py-2'
const button = 'rounded border border-ink px-3 py-1.5 hover:bg-parchment disabled:opacity-40'

export default function Users() {
  const { user: me } = useAuth()
  const [query, setQuery] = useState({ search: '', role: '', page: 1 })
  const [data, setData] = useState(null)
  const [reload, setReload] = useState(0)
  const [notice, setNotice] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [editing, setEditing] = useState(null) // { id, name }
  const [confirm, setConfirm] = useState(null) // { text, action, success }

  useEffect(() => {
    let active = true
    const timer = setTimeout(() => {
      listUsers({ ...query, role: query.role || undefined })
        .then((result) => { if (active) { setData(result); setError('') } })
        .catch((e) => { if (active) setError(errorMessage(e)) })
    }, 300) // wait until typing pauses
    return () => { active = false; clearTimeout(timer) }
  }, [query, reload])

  async function run(action, success) {
    setBusy(true)
    setNotice('')
    try {
      await action()
      setNotice(success)
      setReload((n) => n + 1)
      return true
    } catch (e) {
      setNotice(errorMessage(e))
      return false
    } finally {
      setBusy(false)
    }
  }

  async function addMember(event) {
    event.preventDefault()
    const form = event.target
    const values = Object.fromEntries(new FormData(form))
    if (await run(() => createUser(values), 'User added.')) form.reset()
  }

  async function saveName() {
    if (await run(() => renameUser(editing.id, editing.name), 'Name updated.')) setEditing(null)
  }

  const pages = data ? Math.max(1, Math.ceil(data.total / data.page_size)) : 1

  return (
    <div className="max-w-5xl space-y-8">
      <h1 className="font-serif text-4xl">Users</h1>

      <div className="flex flex-wrap gap-3">
        <input aria-label="Search users" placeholder="Search name or email" className={`${field} min-w-52 flex-1`}
          value={query.search} onChange={(e) => setQuery({ ...query, search: e.target.value, page: 1 })} />
        <select aria-label="Filter by role" className={field} value={query.role}
          onChange={(e) => setQuery({ ...query, role: e.target.value, page: 1 })}>
          <option value="">All roles</option>
          {roles.map((role) => <option key={role}>{role}</option>)}
        </select>
      </div>

      <p role="status" className="text-olive-dark">{error || notice}</p>

      {!data && !error && <p>Loading users...</p>}
      {data?.items.length === 0 && <p>No users match your search.</p>}

      {data?.items.length > 0 && (
        <div className="overflow-x-auto">
          <table className="w-full min-w-[44rem] text-left">
            <thead>
              <tr className="border-b border-ink">
                <th className="py-2">Name</th><th>Email</th><th>Role</th><th>Status</th><th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {data.items.map((user) => (
                <tr key={user.id} className="border-b border-line">
                  <td className="py-3 pr-3 font-semibold">
                    {editing?.id === user.id ? (
                      <input aria-label="Full name" className={field} value={editing.name}
                        onChange={(e) => setEditing({ ...editing, name: e.target.value })} />
                    ) : user.full_name}
                  </td>
                  <td className="pr-3">{user.email}</td>
                  <td>
                    <select aria-label={`Role of ${user.full_name}`} className={field} value={user.role}
                      disabled={busy || user.id === me.id}
                      onChange={(e) => {
                        const role = e.target.value
                        setConfirm({ text: `Make ${user.full_name} ${role}?`, action: () => changeRole(user.id, role), success: 'Role changed.' })
                      }}>
                      {roles.map((role) => <option key={role}>{role}</option>)}
                    </select>
                  </td>
                  <td>{user.is_active ? 'Active' : 'Deactivated'}</td>
                  <td>
                    <div className="flex gap-2">
                      {editing?.id === user.id ? (
                        <button className={button} disabled={busy} onClick={saveName}>Save</button>
                      ) : (
                        <button className={button} onClick={() => setEditing({ id: user.id, name: user.full_name })}>Edit</button>
                      )}
                      <button className={button} disabled={busy || user.id === me.id}
                        onClick={() => setConfirm({
                          text: `${user.is_active ? 'Deactivate' : 'Activate'} ${user.full_name}?`,
                          action: () => changeStatus(user.id, !user.is_active),
                          success: 'Status changed.',
                        })}>
                        {user.is_active ? 'Deactivate' : 'Activate'}
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <div className="flex items-center gap-3">
        <button className={button} disabled={query.page <= 1} onClick={() => setQuery({ ...query, page: query.page - 1 })}>Previous</button>
        <span>Page {query.page} of {pages}</span>
        <button className={button} disabled={query.page >= pages} onClick={() => setQuery({ ...query, page: query.page + 1 })}>Next</button>
      </div>

      <form onSubmit={addMember} className="max-w-md space-y-4 border-t border-ink pt-4">
        <h2 className="font-serif text-2xl">Add a member</h2>
        <Input id="full_name" label="Full name" minLength={2} />
        <Input id="email" label="Email" type="email" autoComplete="off" />
        <Input id="password" label="Temporary password" type="password" minLength={8} autoComplete="new-password" />
        <label className="block font-semibold">
          Role
          <select name="role" defaultValue="viewer" className={`${field} mt-1 w-full font-normal`}>
            {roles.map((role) => <option key={role}>{role}</option>)}
          </select>
        </label>
        <button disabled={busy} className={button}>Add user</button>
      </form>

      {confirm && (
        <Modal title="Please confirm" confirmLabel="Confirm" onClose={() => setConfirm(null)}
          onConfirm={() => { run(confirm.action, confirm.success); setConfirm(null) }}>
          {confirm.text}
        </Modal>
      )}
    </div>
  )
}