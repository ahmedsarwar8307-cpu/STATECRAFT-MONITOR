import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { apiFetch, getCachedJson } from '../lib/api'

const API_BASE = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'
const ARTICLES_URL = `${API_BASE}/api/articles`

function formatDate(value) {
  if (!value) return 'Date unavailable'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return 'Date unavailable'

  return date.toLocaleDateString('en-GB', {
    day: '2-digit',
    month: 'short',
    year: 'numeric',
  }).toUpperCase()
}

function Home() {
  const cachedData = getCachedJson(ARTICLES_URL)
  const [articles, setArticles] = useState(() => cachedData?.articles || [])
  const [loading, setLoading] = useState(() => !cachedData)
  const [error, setError] = useState('')
  const [retryCount, setRetryCount] = useState(0)

  useEffect(() => {
    let active = true

    async function loadLatestReporting() {
      if (!cachedData) setLoading(true)
      setError('')

      try {
        const response = await apiFetch(ARTICLES_URL)
        if (!response.ok) {
          throw new Error('The reporting feed could not be retrieved.')
        }

        const data = await response.json()
        if (active) setArticles(data.articles || [])
      } catch (loadError) {
        if (active) setError(loadError.message || 'Unable to load the reporting feed.')
      } finally {
        if (active) setLoading(false)
      }
    }

    loadLatestReporting()
    return () => {
      active = false
    }
  }, [retryCount])

  const featuredArticle = articles[0]
  const latestArticles = articles.slice(1, 5)
  const latestDate = featuredArticle?.published
  const featuredTopic = featuredArticle?.topics
    ? featuredArticle.topics.split(',')[0].trim()
    : 'GLOBAL AFFAIRS'

  return (
    <>
      <section className="welcome-section">
        <div>
          <div className="eyebrow">
            <span className="status-dot"></span>
            GLOBAL SITUATION OVERVIEW
          </div>

          <h1>
            The world, <em>under observation.</em>
          </h1>

          <p>
            Understand the developments, decisions and forces
            shaping the international order.
          </p>
        </div>

        <div className="date-panel">
          <span>DATA THROUGH</span>
          <strong>{latestDate ? formatDate(latestDate) : 'AWAITING COLLECTION'}</strong>
          <small>BASED ON THE LATEST PUBLISHED ARTICLE</small>
        </div>
      </section>

      <section className="featured-section">
        <div className="section-heading">
          <div>
            <span className="section-kicker">LATEST REPORTING</span>
            <h2>Lead story</h2>
          </div>
          <span className="section-meta">01 / NEWS FEED</span>
        </div>

        {loading && !featuredArticle && (
          <div className="empty-state">
            <h3>Retrieving latest reporting</h3>
            <p>Connecting to the STATECRAFT MONITOR news database.</p>
          </div>
        )}

        {!loading && !featuredArticle && (
          <div className="empty-state">
            <h3>{error ? 'Reporting feed unavailable' : 'No collected reporting yet'}</h3>
            <p>
              {error || 'The lead story will appear here after articles have been collected.'}
            </p>
            {error && (
              <button className="read-button" onClick={() => setRetryCount((count) => count + 1)}>
                RETRY CONNECTION
              </button>
            )}
          </div>
        )}

        {featuredArticle && (
          <div className="featured-card">
            <div className="featured-image">
              <div className="image-overlay">
                <span>GLOBAL AFFAIRS</span>
                <span>ORIGINAL REPORT</span>
              </div>
            </div>

            <div className="featured-copy">
              <span className="story-category">{featuredTopic}</span>

              <h2>{featuredArticle.title}</h2>

              <p>
                {featuredArticle.source || 'Publisher unavailable'} · {formatDate(featuredArticle.published)}
                {' '}· Collected by STATECRAFT MONITOR.
              </p>

              {featuredArticle.link && (
                <a
                  className="read-button"
                  href={featuredArticle.link}
                  target="_blank"
                  rel="noopener noreferrer"
                >
                  READ ORIGINAL REPORT <span>↗</span>
                </a>
              )}
            </div>
          </div>
        )}
      </section>

      <section className="lower-grid">
        <div className="developments-panel">
          <div className="section-heading">
            <div>
              <span className="section-kicker">GLOBAL COVERAGE</span>
              <h2>Latest developments</h2>
            </div>
            <Link className="view-all" to="/world-news">VIEW ALL ↗</Link>
          </div>

          {error && featuredArticle && (
            <div className="empty-state">
              <p>{error}</p>
              <button className="read-button" onClick={() => setRetryCount((count) => count + 1)}>
                RETRY CONNECTION
              </button>
            </div>
          )}

          {!error && latestArticles.length > 0 && (
            <div>
              {latestArticles.map((article, index) => (
                <a
                  className="tool-item"
                  href={article.link}
                  target="_blank"
                  rel="noopener noreferrer"
                  key={article.id}
                >
                  <span>{String(index + 1).padStart(2, '0')}</span>
                  <div>
                    <strong>{article.title}</strong>
                    <small>{article.source || 'Unknown publisher'} · {formatDate(article.published)}</small>
                  </div>
                  <span>↗</span>
                </a>
              ))}
            </div>
          )}

          {!loading && !error && articles.length === 1 && (
            <div className="empty-state">
              <p>One article is currently available in the collected feed.</p>
            </div>
          )}
        </div>

        <aside className="intelligence-panel">
          <span className="section-kicker">RESEARCH ENVIRONMENT</span>
          <h2>Intelligence tools</h2>

          <Link className="tool-item" to="/countries">
            <span>◎</span>
            <div>
              <strong>Country intelligence</strong>
              <small>Explore country-level reporting</small>
            </div>
            <span>↗</span>
          </Link>

          <Link className="tool-item" to="/intelligence">
            <span>⌘</span>
            <div>
              <strong>Regional relationships</strong>
              <small>Examine cross-country coverage</small>
            </div>
            <span>↗</span>
          </Link>

          <Link className="tool-item" to="/strategic-signals">
            <span>◈</span>
            <div>
              <strong>Strategic signals</strong>
              <small>Monitor shifts in reporting</small>
            </div>
            <span>↗</span>
          </Link>

          <div className="panel-footer">
            STATECRAFT MONITOR <span>·</span> RESEARCH
          </div>
        </aside>
      </section>

      <footer className="footer">
        <span>STATECRAFT MONITOR</span>
        <span>GLOBAL AFFAIRS · INTELLIGENCE · RESEARCH</span>
      </footer>
    </>
  )
}

export default Home
