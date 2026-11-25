import { PagePlaceholder } from '../components/PagePlaceholder'

export function TimelinePage() {
  return (
    <PagePlaceholder
      title="Research Timeline"
      description="Chronological record of study events, freezes, runs, and revisions."
      statusNote="No research events recorded yet."
    />
  )
}

export function NotebookPage() {
  return (
    <PagePlaceholder
      title="Research Notebook"
      description="Before/after experiment notes, linked to readings and observations."
      statusNote="Notebook is empty. Entries will persist locally once the notebook feature lands."
    />
  )
}

export function TwinEarthPage() {
  return (
    <PagePlaceholder
      title="Twin Earth Project"
      description="Linguistic inference, environmental difference, and reference in language models. Not yet implemented as a runnable experiment."
      statusNote="Workspace shell only. A text-only simulation cannot by itself establish Putnam’s semantic externalism."
    />
  )
}

export function RunsPage() {
  return (
    <PagePlaceholder
      title="Experiment Runs"
      description="Reopen completed or failed runs with full configuration metadata."
      statusNote="No runs saved."
    />
  )
}

export function DatasetsPage() {
  return (
    <PagePlaceholder
      title="Dataset Library"
      description="Versioned experimental sentences, pilot sets, and challenge sets."
      statusNote="No datasets loaded in the UI yet."
    />
  )
}

export function EvidencePage() {
  return (
    <PagePlaceholder
      title="Evidence Library"
      description="Portfolio artifacts tagged to PHIL 398 rubric skills (manual tagging only)."
      statusNote="No evidence items saved."
    />
  )
}

export function SettingsPage() {
  return (
    <PagePlaceholder
      title="Settings"
      description="Local paths, theme defaults, and model-cache preferences."
      statusNote="Use the top-bar theme control for light/dark/system. Further settings arrive later."
    />
  )
}

export function NotFoundPage() {
  return (
    <PagePlaceholder
      title="Page not found"
      description="That route is not part of the research navigation."
      statusNote="Return to the dashboard from the sidebar."
    />
  )
}
