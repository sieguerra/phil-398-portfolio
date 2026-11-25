import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { HealthStatus } from './components/HealthStatus'

const queryClient = new QueryClient()

function HomePage() {
  return (
    <main className="mx-auto flex min-h-screen max-w-3xl flex-col gap-8 px-6 py-12">
      <header className="space-y-3">
        <p className="text-sm tracking-wide text-[var(--muted)] uppercase">
          PHIL 398 · Local research instrument
        </p>
        <h1 className="m-0 text-4xl font-normal tracking-tight">
          Language &amp; Meaning Lab
        </h1>
        <p className="m-0 max-w-2xl text-lg leading-relaxed text-[var(--muted)]">
          An academic environment for investigating language, meaning, and large
          language models. Experimental results are computed locally and never
          fabricated.
        </p>
      </header>

      <section aria-labelledby="status-heading" className="space-y-3">
        <h2 id="status-heading" className="m-0 text-xl font-normal">
          System status
        </h2>
        <HealthStatus />
      </section>

      <section className="space-y-2 text-sm text-[var(--muted)]">
        <p className="m-0">
          Scaffold only — Week 1 Experiment 01 and portfolio workspaces land in
          later pull requests (see <code>docs/ROADMAP.md</code>).
        </p>
      </section>
    </main>
  )
}

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  )
}
