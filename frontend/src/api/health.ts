export type HealthResponse = {
  api: "ok"
  database: "connected" | "disconnected"
  database_name: string | null
  database_error: string | null
}

export async function fetchHealth(): Promise<HealthResponse> {
  let response: Response
  try {
    response = await fetch("/api/health")
  } catch {
    throw new Error("The API is not reachable. Start the backend on port 8000.")
  }

  const body = await response.text()
  if (response.status !== 200 && response.status !== 503) {
    throw new Error(`Health check failed (${response.status}).`)
  }

  try {
    return JSON.parse(body) as HealthResponse
  } catch {
    throw new Error("Health check returned a response that was not JSON.")
  }
}
