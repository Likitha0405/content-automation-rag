import { useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import AuthLayout from '../layouts/AuthLayout'
import Input from '../components/ui/Input'
import Button from '../components/ui/Button'
import { useAuth } from '../context/AuthContext'
import { errorMessage } from '../utils/errors'

export default function Login() {
  const { login } = useAuth()
  const navigate = useNavigate()
  const { state } = useLocation()
  const [message, setMessage] = useState(state?.message ?? '')
  const [busy, setBusy] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()
    setBusy(true)
    setMessage('')
    try {
      await login(Object.fromEntries(new FormData(event.target)))
      navigate('/')
    } catch (error) {
      setMessage(errorMessage(error))
      setBusy(false)
    }
  }

  return (
    <AuthLayout title="Sign in">
      <form onSubmit={handleSubmit} className="space-y-4">
        <Input id="email" label="Email" type="email" autoComplete="email" />
        <Input id="password" label="Password" type="password" autoComplete="current-password" />
        <Button type="submit" disabled={busy}>{busy ? 'Signing in...' : 'Sign in'}</Button>
      </form>
      <p role="status" className="mt-4 text-olive-dark">{message}</p>
      <p className="mt-4">
        New here? <Link to="/register" className="text-orange-dark underline">Create an account</Link>
      </p>
    </AuthLayout>
  )
}