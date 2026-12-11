import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { DatasetTable } from './features/datasets/DatasetTable'
import { InceArchitecture } from './features/ince/InceArchitecture'
import { InceAudit } from './features/ince/InceAudit'
import { InceCommitments } from './features/ince/InceCommitments'
import { InceEvaluate } from './features/ince/InceEvaluate'
import { InceExplorer } from './features/ince/InceExplorer'
import { InceFollowup } from './features/ince/InceFollowup'
import { InceInterpretation } from './features/ince/InceInterpretation'
import { InceJournal } from './features/ince/InceJournal'
import { InceNetwork } from './features/ince/InceNetwork'
import { InceOverview } from './features/ince/InceOverview'
import { IncePhilNotebook } from './features/ince/IncePhilNotebook'
import { InceProfessorExport } from './features/ince/InceProfessorExport'
import { InceResults } from './features/ince/InceResults'
import { InceRunner } from './features/ince/InceRunner'
import { InceStageAnalysis } from './features/ince/InceStageAnalysis'
import { InceWorkspace } from './features/ince/InceWorkspace'
import { WeekAnalysis } from './features/week/WeekAnalysis'
import { WeekDesign } from './features/week/WeekDesign'
import { WeekNotes } from './features/week/WeekNotes'
import { WeekOverview } from './features/week/WeekOverview'
import { WeekResults } from './features/week/WeekResults'
import { WeekRunner } from './features/week/WeekRunner'
import { WeekWorkspace } from './features/week/WeekWorkspace'
import { AppLayout } from './layouts/AppLayout'
import { ThemeProvider } from './lib/theme'
import { DashboardPage } from './pages/DashboardPage'
import {
  EvidencePage,
  NotebookPage,
  NotFoundPage,
  RunsPage,
  TimelinePage,
  TwinEarthPage,
} from './pages/StaticPages'
import { SettingsPage } from './pages/SettingsPage'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 10_000,
    },
  },
})

export default function App() {
  return (
    <ThemeProvider>
      <QueryClientProvider client={queryClient}>
        <BrowserRouter>
          <Routes>
            <Route element={<AppLayout />}>
              <Route index element={<DashboardPage />} />
              <Route path="ince" element={<InceWorkspace />}>
                <Route index element={<Navigate to="overview" replace />} />
                <Route path="overview" element={<InceOverview />} />
                <Route path="evaluate" element={<InceEvaluate />} />
                <Route path="explorer" element={<InceExplorer />} />
                <Route path="audit" element={<InceAudit />} />
                <Route path="stage-analysis" element={<InceStageAnalysis />} />
                <Route path="notebook" element={<IncePhilNotebook />} />
                <Route path="followup" element={<InceFollowup />} />
                <Route path="professor-export" element={<InceProfessorExport />} />
                <Route path="runner" element={<InceRunner />} />
                <Route path="results" element={<InceResults />} />
                <Route path="network" element={<InceNetwork />} />
                <Route path="commitments" element={<InceCommitments />} />
                <Route path="interpretation" element={<InceInterpretation />} />
                <Route path="journal" element={<InceJournal />} />
                <Route path="architecture" element={<InceArchitecture />} />
              </Route>
              <Route path="timeline" element={<TimelinePage />} />
              <Route path="notebook" element={<NotebookPage />} />
              <Route path="weeks/:weekId" element={<WeekWorkspace />}>
                <Route index element={<Navigate to="overview" replace />} />
                <Route path="overview" element={<WeekOverview />} />
                <Route path="notes" element={<WeekNotes />} />
                <Route path="design" element={<WeekDesign />} />
                <Route path="runner" element={<WeekRunner />} />
                <Route path="results" element={<WeekResults />} />
                <Route path="analysis" element={<WeekAnalysis />} />
              </Route>
              <Route path="twin-earth" element={<TwinEarthPage />} />
              <Route path="runs" element={<RunsPage />} />
              <Route path="datasets" element={<DatasetTable />} />
              <Route path="evidence" element={<EvidencePage />} />
              <Route path="settings" element={<SettingsPage />} />
              <Route path="404" element={<NotFoundPage />} />
              <Route path="*" element={<Navigate to="/404" replace />} />
            </Route>
          </Routes>
        </BrowserRouter>
      </QueryClientProvider>
    </ThemeProvider>
  )
}
