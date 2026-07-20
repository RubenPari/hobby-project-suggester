export interface Stack { frontend: string; backend: string; database: string }
export interface Suggestion {
  title: string; tagline: string; stack: Stack; why: string;
  difficulty: 'facile' | 'medio' | 'avanzato'; features: string[];
}
export interface RepoSummary {
  name: string; language: string | null; description: string | null;
  topics: string[]; stargazers_count: number; updated_at: string;
}
export interface Profile {
  username: string; repo_count: number;
  languages: Record<string, number>; repos: RepoSummary[];
}
export interface SuggestionsResponse { profile: Profile; suggestions: Suggestion[] }

export async function getSuggestions(username: string): Promise<SuggestionsResponse> {
  const res = await fetch('/api/suggestions', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username }),
  })
  const json = await res.json()
  if (!res.ok) throw new Error(json.error)
  return json as SuggestionsResponse
}
