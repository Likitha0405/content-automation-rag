export default function Input({ label, id, ...props }) {
  return (
    <div>
      <label htmlFor={id} className="mb-1 block font-semibold">{label}</label>
      <input
        id={id}
        name={id}
        required
        className="w-full rounded border border-field bg-paper px-3 py-2"
        {...props}
      />
    </div>
  )
}