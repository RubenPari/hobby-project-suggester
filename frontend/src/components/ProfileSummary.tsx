import type { Profile } from '../api'

export function ProfileSummary({ profile }: { profile: Profile }) {
  return (
    <section class="profile-summary">
      <h2>Profilo di {profile.username}</h2>
      <p class="repo-count">{profile.repo_count} repository pubblici analizzati</p>
      <div class="chips">
        {Object.entries(profile.languages).map(([lang, count]) => (
          <span class="chip" key={lang}>
            {lang} <strong>{count}</strong>
          </span>
        ))}
      </div>
    </section>
  )
}
