import { useState } from 'react'

const platforms = ['Instagram', 'Facebook', 'LinkedIn', 'YouTube', 'X']

export default function Accounts() {
  const [message, setMessage] = useState('')

  return (
    <div className="max-w-4xl space-y-6">
      <h1 className="font-serif text-4xl">Accounts</h1>
      <p role="status" className="text-olive-dark">{message}</p>
      <ul className="border-t border-ink">
        {platforms.map((name) => (
          <li key={name} className="flex items-center gap-4 border-b border-line py-4">
            <span aria-hidden="true" className="grid h-11 w-11 place-items-center rounded bg-parchment font-serif text-xl">
              {name[0]}
            </span>
            <div className="flex-1">
              <p className="font-semibold">{name}</p>
              <p className="text-olive-dark">Not connected</p>
            </div>
            <button
              onClick={() => setMessage(`${name} connection is not available yet. It will be added in Step 13.`)}
              className="rounded border border-ink px-4 py-2 hover:bg-parchment"
            >
              Connect
            </button>
          </li>
        ))}
      </ul>
    </div>
  )
}