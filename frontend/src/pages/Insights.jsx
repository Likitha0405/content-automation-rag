const sections = [
  { title: 'Engagement', text: 'Thursday had the highest engagement this week and Saturday the lowest.' },
  { title: 'Improve your content', text: 'Open captions with the main benefit and end with one clear action.' },
  { title: 'What to post next', text: 'Try a behind-the-scenes post about how your product is made.' },
]

export default function Insights() {
  return (
    <div className="max-w-3xl space-y-8">
      <header>
        <h1 className="font-serif text-4xl">AI insights</h1>
        <p className="mt-2 text-olive-dark">Sample text written for design. No AI analysis has run.</p>
      </header>

      <p className="border-l-4 border-orange pl-5 font-serif text-2xl leading-snug md:text-3xl">
        Instagram brought the most engagement, ahead of Facebook and LinkedIn.
      </p>

      {sections.map((section) => (
        <section key={section.title} className="border border-line bg-paper p-6">
          <h2 className="font-serif text-2xl">{section.title}</h2>
          <p className="mt-2">{section.text}</p>
        </section>
      ))}
    </div>
  )
}