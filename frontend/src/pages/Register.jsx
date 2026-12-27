import { useState } from 'react'
import { Link } from 'react-router-dom'
import AuthLayout from '../layouts/AuthLayout'
import Input from '../components/ui/Input'
import Button from '../components/ui/Button'

export default function Register() {
  const [message, setMessage] = useState('')

  function handleSubmit(event) {
    event.preventDefault()
    const form = new FormData(event.target)
    if (form.get('password') !== form.get('confirm')) {
      setMessage('The passwords do not match. Type them again.')
      return
    }
    setMessage('Registration is not connected yet. No account was created.')
  }

  return (
    <AuthLayout title="Create account">
      <form onSubmit={handleSubmit} className="space-y-4">
        <Input id="name" label="Full name" autoComplete="name" />
        <Input id="email" label="Email" type="email" autoComplete="email" />
        <Input id="password" label="Password (8 characters or more)" type="password" minLength={8} autoComplete="new-password" />
        <Input id="confirm" label="Confirm password" type="password" autoComplete="new-password" />
        <Button type="submit">Create account</Button>
      </form>
      <p role="status" className="mt-4 text-olive-dark">{message}</p>
      <p className="mt-4">
        Have an account? <Link to="/login" className="text-orange-dark underline">Sign in</Link>
      </p>
    </AuthLayout>
  )
}