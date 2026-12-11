export default function About() {
  return (
    <div className="text-gray-900 antialiased">
      <main className="max-w-3xl mx-auto px-6 py-16 md:py-24">
        {/* Hero */}
        <header className="text-center mb-16">
          <h1 className="text-4xl md:text-5xl font-bold tracking-tight text-gray-900 mb-6">
            About Your Health Your Data
          </h1>
          <p className="text-lg text-gray-600 leading-relaxed max-w-2xl mx-auto">
            A privacy-first, open-source tool to help you understand your own
            health data.
          </p>
        </header>

        {/* Philosophy */}
        <section className="mb-16">
          <h2 className="text-2xl font-bold text-gray-900 mb-6">
            Why This Exists
          </h2>
          <div className="space-y-4 text-gray-600 leading-relaxed">
            <p> We could not find a existing, easy-to-use and secure tool
              to provide in-depth health data analysis, so we decided to create it!
              Rather than rely solely on proprietary systems and data sets to get your
              health insights, simply export your data here and you can get more
              advanced and thorough information while keeping control of your data with
              an anonymous username!
            </p>
          </div>
        </section>


        {/* Suspicious? */}
        <section className="mb-16">
          <h2 className="text-2xl font-bold text-gray-900 mb-6">
            What's the catch?
          </h2>
          <div className="space-y-4 text-gray-600 leading-relaxed">
            <p> Mostly that this site is an open-source educational resource,
              and although your data is secure here, the site itself may not outlive
              some of the providers of the health metrics (such as a company like Samsung).
              Up to a certain scale, it should not be overly costly to run this site and we
              believe the usefulness of it far exceeds said cost. Should this change, all efforts
              will be made to communicate any changes well before they occur. Thank you for
              trying it out! :)
            </p>
          </div>
        </section>

        {/* Privacy */}
        <section className="mb-16">
          <h2 className="text-2xl font-bold text-gray-900 mb-6">
            Our Privacy Policy
          </h2>
          <div className="space-y-4 text-gray-600 leading-relaxed">
            <a href="/privacy" className="hover:underline font-medium">
              Read more here.
            </a>
          </div>
        </section>

        {/* License */}
        <section className="pt-8 border-t border-gray-100">
          <h2 className="text-2xl font-bold text-gray-900 mb-4">License</h2>
          <p className="text-gray-600">
            Your Health Your Data is released under the{' '}
            <a href="https://github.com/gueejla/yourhealth-yourdata/blob/main/LICENSE" className="text-blue-600 hover:underline font-medium">
              MIT License
            </a>
            .
          </p>
        </section>
      </main>
    </div>
  )
}
