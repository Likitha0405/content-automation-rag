import { useState } from 'react'
import Input from '../components/ui/Input'
import Button from '../components/ui/Button'

function Group({ title, children }) {
  return (
    <fieldset className="space-y-4 border-t border-ink pt-4">
      <legend className="pr-3 font-serif text-2xl">{title}</legend>
      {children}
    </fieldset>
  )
}

function Select({ label, options }) {
  return (
    <label className="block font-semibold">
      {label}
      <select className="mt-1 w-full rounded border border-field bg-paper px-3 py-2 font-normal">
        {options.map((option) => <option key={option}>{option}</option>)}
      </select>
    </label>
  )
}

function Check({ label }) {
  return (
    <label className="flex items-center gap-3">
      <input type="checkbox" defaultChecked className="h-4 w-4 accent-orange-dark" />
      {label}
    </label>
  )
}

export default function Settings() {
  const [message, setMessage] = useState('')

  function handleSubmit(event) {
    event.preventDefault()
    setMessage('Saving is not connected yet. Nothing was saved.')
  }

  return (
    <form onSubmit={handleSubmit} className="max-w-xl space-y-8">
      <h1 className="font-serif text-4xl">Settings</h1>
      <Group title="Profile">
        <Input id="name" label="Full name" />
        <Input id="email" label="Email" type="email" />
      </Group>
      <Group title="Account preferences">
        <Select label="Default platform" options={['Instagram', 'Facebook', 'LinkedIn', 'X', 'YouTube']} />
        <Select label="Default tone" options={['Friendly', 'Professional', 'Playful', 'Informative']} />
      </Group>
      <Group title="Notifications">
        <Check label="Tell me when publishing fails" />
        <Check label="Tell me when a post needs approval" />
      </Group>
      <Group title="Application">
        <Select label="Time zone" options={['Asia/Kolkata', 'UTC']} />
      </Group>
      <Button type="submit">Save changes</Button>
      <p role="status" className="text-olive-dark">{message}</p>
    </form>
  )
}