
import { Search, Clock3 } from 'lucide-react'
import { useLocation, useNavigate } from 'react-router-dom'

const pageNames = {
  '/': 'OVERVIEW',
  '/world-news': 'WORLD NEWS',
  '/countries': 'REGIONS & COUNTRIES',
  '/intelligence': 'INTELLIGENCE',
  '/trends': 'GEOPOLITICAL TRENDS',
  '/research': 'RESEARCH',
  '/reports': 'REPORTS & BRIEFINGS',
  '/events': 'EVENTS & WATCHLIST',
  '/strategic-signals': 'STRATEGIC SIGNALS',
  '/source-analysis': 'SOURCE RELIABILITY',
}

function Topbar() {
  const location = useLocation()
  const navigate = useNavigate()
  const currentPage = pageNames[location.pathname] || 'OVERVIEW'

  return (
    <header className="topbar">
      <div className="breadcrumb">
        GLOBAL INTELLIGENCE <span>/</span> {currentPage}
      </div>

      <div className="topbar-right">
        <button className="icon-button" aria-label="Search news" title="Search news" onClick={() => navigate('/world-news')}>
          <Search size={18} />
        </button>

        <button className="icon-button" aria-label="Open event tracking" title="Open event tracking" onClick={() => navigate('/events')}>
          <Clock3 size={18} />
        </button>

        <div className="topbar-divider"></div>
        <span className="edition">GLOBAL EDITION</span>
      </div>
    </header>
  )
}

export default Topbar
