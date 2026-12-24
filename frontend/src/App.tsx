import { useCallback, useEffect, useState } from "react"
import { fetchHealth, type HealthResponse } from "./api/health.ts"

type LoadState =
  | { status: "loading" }
  | { status: "ready"; health: HealthResponse }
  | { status: "unreachable"; message: string }

export default function App() {
  const [state, setState] = useState<LoadState>({ status: "loading" })

  const load = useCallback(async () => {
    setState({ status: "loading" })
    try {
      const health = await fetchHealth()
      setState({ status: "ready", health })
    } catch (error) {
      const message = error instanceof Error ? error.message : "Health check failed."
      setState({ status: "unreachable", message })
    }
  }, [])

  useEffect(() => {
    void load()
  }, [load])

  const databaseConnected = state.status === "ready" && state.health.database === "connected"

  return (
    <main className="mx-auto flex min-h-screen max-w-3xl flex-col gap-8 px-6 py-16">
      <header className="flex flex-col gap-3">
        <h1 className="text-3xl font-semibold tracking-tight text-slate-900">DevIntel</h1>
        <p className="max-w-2xl text-slate-600">
          Service status for the API and its PostgreSQL connection.
        </p>
      </header>

      <section className="grid gap-4 sm:grid-cols-2">
        <StatusCard
          label="API"
          value={state.status === "unreachable" ? "Unreachable" : "Running"}
          tone={state.status === "unreachable" ? "bad" : state.status === "loading" ? "pending" : "good"}
          detail={
            state.status === "unreachable"
              ? state.message
              : "The frontend reached GET /api/health."
          }
        />
        <StatusCard
          label="PostgreSQL"
          value={
            state.status === "ready"
              ? databaseConnected
                ? "Connected"
                : "Disconnected"
              : state.status === "loading"
                ? "Checking"
                : "Unknown"
          }
          tone={
            state.status !== "ready" ? "pending" : databaseConnected ? "good" : "bad"
          }
          detail={databaseDetail(state)}
        />
      </section>

      <div>
        <button
          type="button"
          onClick={() => void load()}
          className="rounded-md bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-700 disabled:cursor-wait disabled:opacity-60"
          disabled={state.status === "loading"}
        >
          {state.status === "loading" ? "Checking…" : "Check again"}
        </button>
      </div>
    </main>
  )
}

function databaseDetail(state: LoadState): string {
  if (state.status === "loading") {
    return "Waiting for the API response."
  }
  if (state.status === "unreachable") {
    return "Database status is unavailable until the API responds."
  }
  if (state.health.database === "connected") {
    return state.health.database_name
      ? `SELECT 1 succeeded on database “${state.health.database_name}”.`
      : "SELECT 1 succeeded."
  }
  return state.health.database_error ?? "The database check failed."
}

function StatusCard({
  label,
  value,
  detail,
  tone,
}: {
  label: string
  value: string
  detail: string
  tone: "good" | "bad" | "pending"
}) {
  const toneClass =
    tone === "good"
      ? "text-emerald-700"
      : tone === "bad"
        ? "text-red-700"
        : "text-slate-500"

  return (
    <article className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
      <h2 className="text-sm font-medium text-slate-500">{label}</h2>
      <p className={`mt-2 text-2xl font-semibold ${toneClass}`}>{value}</p>
      <p className="mt-3 text-sm leading-6 text-slate-600">{detail}</p>
    </article>
  )
}
