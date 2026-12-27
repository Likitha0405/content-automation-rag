export default function AuthLayout({ title, children }) {
  return (
    <div className="grid min-h-screen md:grid-cols-[5fr_4fr]">
      <section className="flex flex-col justify-between gap-6 bg-parchment p-8 md:p-14">
        <span className="font-serif text-2xl">Content Desk</span>
        <p className="max-w-lg font-serif text-3xl leading-tight md:text-5xl">
          Write every post from what your business already knows.
        </p>
        <span className="text-olive-dark">RAG-powered content automation</span>
      </section>
      <main className="flex items-center justify-center p-8">
        <div className="w-full max-w-sm">
          <h1 className="mb-6 font-serif text-4xl">{title}</h1>
          {children}
        </div>
      </main>
    </div>
  )
}