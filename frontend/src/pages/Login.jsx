import { useState } from 'react'
import { Link } from 'react-router-dom'
import AuthLayout from '../layouts/AuthLayout'
import Input from '../components/ui/Input'
import Button from '../components/ui/Button'

export default function Login() {
  const [message, setMessage] = useState('')

  function handleSubmit(event) {
    event.preventDefault()
    setMessage('Sign-in is not connected yet. It will be added in Step 5.')
  }

  return (
    <AuthLayout title="Sign in">
      <form onSubmit={handleSubmit} className="space-y-4">
        <Input id="email" label="Email" type="email" autoComplete="email" />
        <Input id="password" label="Password" type="password" autoComplete="current-password" />
        <Button type="submit">Sign in</Button>
      </form>
      <p role="status" className="mt-4 text-olive-dark">{message}</p>
      <p className="mt-4">
        New here? <Link to="/register" className="text-orange-dark underline">Create an account</Link>
      </p>
    </AuthLayout>
  )
}