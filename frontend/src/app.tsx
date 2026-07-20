import { useState } from 'preact/hooks'
import { getSuggestions, type SuggestionsResponse } from './api'
import { ProfileSummary } from './components/ProfileSummary'
import { SuggestionCard } from './components/SuggestionCard'
import './style.css'

export function App() {
  const [username, setUsername] = useState('RubenPari')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<SuggestionsResponse | null>(null)

  const onSubmit = async (e: Event) => {
    e.preventDefault()
    if (loading) return
    setLoading(true)
    setError(null)
    setResult(null)
    try {
      setResult(await getSuggestions(username.trim()))
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err))
    } finally {
      setLoading(false)
    }
  }

  return (
    <main class="container">
      <h1>Hobby Project Suggester</h1>
      <p class="subtitle">
        Sei progetti full-stack su misura, generati dai tuoi repository GitHub.
      </p>

      <form class="search-form" onSubmit={onSubmit}>
        <input
          type="text"
          value={username}
          onInput={(e) => setUsername((e.target as HTMLInputElement).value)}
          placeholder="username GitHub"
          aria-label="username GitHub"
        />
        <button type="submit" disabled={loading || !username.trim()}>
          {loading ? 'Sto pensando…' : 'Suggerisci progetti'}
        </button>
      </form>

      {error && (
        <div class="error-banner" role="alert">
          {error}
        </div>
      )}

      {result && (
        <>
          <ProfileSummary profile={result.profile} />
          <div class="cards-grid">
            {result.suggestions.map((s) => (
              <SuggestionCard key={s.title} s={s} />
            ))}
          </div>
        </>
      )}
    </main>
  )
}
