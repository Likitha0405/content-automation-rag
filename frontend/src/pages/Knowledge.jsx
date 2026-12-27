import { useState } from 'react'
import { Upload, Trash2 } from 'lucide-react'
import Modal from '../components/ui/Modal'

const samples = [
  { id: 1, name: 'brand-guidelines.pdf', size: '1.2 MB', added: '20 Dec', status: 'Sample: processed' },
  { id: 2, name: 'product-catalogue.docx', size: '640 KB', added: '26 Dec', status: 'Sample: processing' },
]

export default function Knowledge() {
  const [documents, setDocuments] = useState(samples)
  const [target, setTarget] = useState(null)
  const [message, setMessage] = useState('')

  function addFiles(fileList) {
    const files = Array.from(fileList)
    const valid = files.filter((file) => /\.(pdf|docx|txt)$/i.test(file.name))
    const added = valid.map((file, index) => ({
      id: `${Date.now()}-${index}`,
      name: file.name,
      size: `${Math.ceil(file.size / 1024)} KB`,
      added: 'Just now',
      status: 'Selected, not uploaded',
    }))
    setDocuments((current) => [...added, ...current])
    setMessage(
      valid.length < files.length
        ? 'Some files were skipped. Choose PDF, DOCX or TXT files.'
        : 'Upload is not connected yet. Files stay on your computer.'
    )
  }

  function remove() {
    setDocuments(documents.filter((doc) => doc.id !== target.id))
    setTarget(null)
  }

  return (
    <div className="max-w-5xl space-y-8">
      <header>
        <h1 className="font-serif text-4xl">Knowledge base</h1>
        <p className="mt-2 text-olive-dark">The documents your posts will be written from.</p>
      </header>

      <label
        onDragOver={(e) => e.preventDefault()}
        onDrop={(e) => { e.preventDefault(); addFiles(e.dataTransfer.files) }}
        className="flex cursor-pointer flex-col items-center gap-2 border-2 border-dashed border-field bg-parchment p-10 text-center transition-colors hover:border-orange focus-within:border-orange"
      >
        <Upload size={28} />
        <span className="font-serif text-2xl">Drop documents here or choose files</span>
        <span className="text-olive-dark">PDF, DOCX or TXT</span>
        <input
          type="file"
          multiple
          accept=".pdf,.docx,.txt"
          className="sr-only"
          onChange={(e) => { addFiles(e.target.files); e.target.value = '' }}
        />
      </label>
      <p role="status" className="text-olive-dark">{message}</p>

      {documents.length === 0 ? (
        <p>No documents yet. Add a file to start your library.</p>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full min-w-[36rem] text-left">
            <thead>
              <tr className="border-b border-ink">
                <th className="py-2">Name</th>
                <th>Size</th>
                <th>Added</th>
                <th>Status</th>
                <th><span className="sr-only">Actions</span></th>
              </tr>
            </thead>
            <tbody>
              {documents.map((doc) => (
                <tr key={doc.id} className="border-b border-line hover:bg-paper">
                  <td className="py-3 font-semibold">{doc.name}</td>
                  <td>{doc.size}</td>
                  <td>{doc.added}</td>
                  <td className="text-olive-dark">{doc.status}</td>
                  <td>
                    <button onClick={() => setTarget(doc)} aria-label={`Delete ${doc.name}`} className="p-2 hover:text-orange-dark">
                      <Trash2 size={18} />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {target && (
        <Modal title="Remove document?" confirmLabel="Remove" onConfirm={remove} onClose={() => setTarget(null)}>
          {target.name} will be removed from this screen. The file on your computer is not affected.
        </Modal>
      )}
    </div>
  )
}