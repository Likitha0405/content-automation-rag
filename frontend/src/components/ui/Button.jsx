export default function Button({ children, ...props }) {
  return (
    <button
      className="w-full rounded bg-orange-dark px-5 py-2.5 font-semibold text-white transition-colors hover:bg-ink"
      {...props}
    >
      {children}
    </button>
  )
}