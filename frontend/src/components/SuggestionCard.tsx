import type { Suggestion } from '../api'

export function SuggestionCard({ s }: { s: Suggestion }) {
  return (
    <article class="card">
      <header class="card-header">
        <h3>{s.title}</h3>
        <span class={`badge badge-${s.difficulty}`}>{s.difficulty}</span>
      </header>
      <p class="tagline">{s.tagline}</p>
      <dl class="stack">
        <div>
          <dt>Frontend</dt>
          <dd>{s.stack.frontend}</dd>
        </div>
        <div>
          <dt>Backend</dt>
          <dd>{s.stack.backend}</dd>
        </div>
        <div>
          <dt>Database</dt>
          <dd>{s.stack.database}</dd>
        </div>
      </dl>
      <p class="why">{s.why}</p>
      <ul class="features">
        {s.features.map((f) => (
          <li key={f}>{f}</li>
        ))}
      </ul>
    </article>
  )
}
