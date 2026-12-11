import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useEffect, useState, type FormEvent } from 'react'
import {
  Field,
  Panel,
  btnGhost,
  btnPrimary,
  inputClass,
} from '../components/ui/Panel'
import { fetchLlmConfig, probeLlm, saveLlmConfig } from '../services/api'

export function SettingsPage() {
  const queryClient = useQueryClient()
  const configQuery = useQuery({ queryKey: ['llm-config'], queryFn: fetchLlmConfig })
  const [baseUrl, setBaseUrl] = useState('')
  const [apiKey, setApiKey] = useState('')
  const [model, setModel] = useState('')
  const [probeMessage, setProbeMessage] = useState<string | null>(null)

  useEffect(() => {
    if (!configQuery.data) return
    setBaseUrl(configQuery.data.base_url)
    setModel(configQuery.data.model)
    setApiKey('')
  }, [configQuery.data])

  const saveMutation = useMutation({
    mutationFn: saveLlmConfig,
    onSuccess: async () => {
      setApiKey('')
      setProbeMessage(null)
      await queryClient.invalidateQueries({ queryKey: ['llm-config'] })
      await queryClient.invalidateQueries({ queryKey: ['health'] })
    },
  })

  const probeMutation = useMutation({
    mutationFn: probeLlm,
    onSuccess: (result) => setProbeMessage(result.detail),
    onError: (err: Error) => setProbeMessage(err.message),
  })

  const onSave = (event: FormEvent) => {
    event.preventDefault()
    saveMutation.mutate({ base_url: baseUrl, api_key: apiKey, model })
  }

  return (
    <div className="mx-auto max-w-xl space-y-4">
      <header className="space-y-2">
        <h1 className="m-0 text-3xl font-normal tracking-tight">Settings</h1>
        <p className="m-0 text-[var(--muted)]">
          Week 1 uses <strong>local</strong> BERT + Word2Vec only. Remote LLM
          endpoints are optional for later weeks.
        </p>
      </header>

      <Panel title="Week 1 — local embedding models">
        <ul className="mt-0 mb-0 list-disc space-y-1 pl-5 text-sm text-[var(--muted)]">
          <li>
            Primary: <code>google-bert/bert-base-uncased</code> via Hugging Face /
            PyTorch (contextual layer 8)
          </li>
          <li>Baseline: Gensim Word2Vec trained on text8 (static)</li>
          <li>
            Prepare and run from{' '}
            <a className="text-[var(--accent)]" href="/weeks/1/runner">
              Week 1 → Experiment Runner
            </a>
          </li>
        </ul>
      </Panel>

      <Panel title="Later weeks — remote LLM API (optional)">
        <p className="mt-0 mb-4 text-sm text-[var(--muted)]">
          OpenAI-compatible base URL + API key for future chat / agent experiments.
          <strong> Not used by Experiment 01.</strong> Keys stay in local{' '}
          <code>data/llm_config.json</code> (gitignored).
        </p>
        <form className="grid gap-4" onSubmit={onSave}>
          <Field
            label="Base URL"
            hint="Example: https://api.openai.com/v1 — leave empty until later weeks"
          >
            <input
              className={inputClass}
              value={baseUrl}
              onChange={(e) => setBaseUrl(e.target.value)}
              placeholder="https://…/v1"
              autoComplete="off"
            />
          </Field>
          <Field
            label="API key"
            hint={
              configQuery.data?.api_key_set
                ? `Saved key ${configQuery.data.api_key_preview}. Leave blank to keep it.`
                : 'Optional until a later-week experiment needs it.'
            }
          >
            <input
              className={inputClass}
              type="password"
              value={apiKey}
              onChange={(e) => setApiKey(e.target.value)}
              placeholder={
                configQuery.data?.api_key_set ? '•••••••• (unchanged)' : 'sk-…'
              }
              autoComplete="off"
            />
          </Field>
          <Field label="Default model id">
            <input
              className={inputClass}
              value={model}
              onChange={(e) => setModel(e.target.value)}
              placeholder="for later weeks"
              autoComplete="off"
            />
          </Field>
          <div className="flex flex-wrap gap-2">
            <button
              type="submit"
              className={btnPrimary}
              disabled={saveMutation.isPending || !baseUrl.trim()}
            >
              {saveMutation.isPending ? 'Saving…' : 'Save for later weeks'}
            </button>
            <button
              type="button"
              className={btnGhost}
              disabled={probeMutation.isPending || !baseUrl.trim()}
              onClick={() => probeMutation.mutate()}
            >
              {probeMutation.isPending ? 'Testing…' : 'Test connection'}
            </button>
          </div>
          {saveMutation.isSuccess ? (
            <p className="m-0 text-sm text-[var(--ok)]">Saved (not used by Week 1).</p>
          ) : null}
          {probeMessage ? (
            <p className="m-0 text-sm text-[var(--muted)]">{probeMessage}</p>
          ) : null}
        </form>
      </Panel>
    </div>
  )
}
