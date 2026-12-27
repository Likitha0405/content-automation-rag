import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import AuthLayout from '../layouts/AuthLayout'
import Input from '../components/ui/Input'
import Button from '../components/ui/Button'
import { registerUser } from '../services/authService'
import { errorMessage } from '../utils/errors'

export default function Register() {
  const navigate = useNavigate()
  const [message, setMessage] = useState('')
  const [busy, setBusy] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()
    const { confirm, ...data } = Object.fromEntries(new FormData(event.target))
    if (data.password !== confirm) {
      setMessage('The passwords do not match. Type them again.')
      return
    }
    setBusy(true)
    setMessage('')
    try {
      await registerUser({ full_name: data.name, email: data.email, password: data.password })
      navigate('/login', { state: { message: 'Account created. Sign in to continue.' } })
    } catch (error) {
      setMessage(errorMessage(error))
      setBusy(false)
    }
  }

  return (
    <AuthLayout title="Create account">
      <form onSubmit={handleSubmit} className="space-y-4">
        <Input id="name" label="Full name" minLength={2} autoComplete="name" />
        <Input id="email" label="Email" type="email" autoComplete="email" />
        <Input id="password" label="Password (8 characters or more)" type="password" minLength={8} autoComplete="new-password" />
        <Input id="confirm" label="Confirm password" type="password" autoComplete="new-password" />
        <Button type="submit" disabled={busy}>{busy ? 'Creating...' : 'Create account'}</Button>
      </form>
      <p role="status" className="mt-4 text-olive-dark">{message}</p>
      <p className="mt-4">
        Have an account? <Link to="/login" className="text-orange-dark underline">Sign in</Link>
      </p>
    </AuthLayout>
  )
}