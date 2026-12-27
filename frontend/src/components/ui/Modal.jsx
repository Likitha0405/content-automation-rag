import { useEffect, useRef } from 'react'

export default function Modal({ title, children, confirmLabel, onConfirm, onClose }) {
  const ref = useRef(null)

  useEffect(() => {
    if (!ref.current.open) ref.current.showModal()
  }, [])

  return (
    <dialog ref={ref} onClose={onClose} className="m-auto w-[min(24rem,90vw)] rounded border border-line bg-paper p-6 text-ink shadow-xl backdrop:bg-ink/50">
      <h2 className="font-serif text-2xl">{title}</h2>
      <p className="mt-2">{children}</p>
      <div className="mt-6 flex justify-end gap-3">
        <button onClick={onClose} className="rounded border border-ink px-4 py-2">Cancel</button>
        <button onClick={onConfirm} className="rounded bg-orange-dark px-4 py-2 text-white">{confirmLabel}</button>
      </div>
    </dialog>
  )
}