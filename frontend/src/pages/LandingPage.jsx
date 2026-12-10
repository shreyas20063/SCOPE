import React, { useState, useEffect, useMemo, useCallback } from 'react'
import { Link, useLocation } from 'react-router-dom'
import api from '../services/api'
import SimulationCard from '../components/SimulationCard'
import '../styles/Landing.css'

/* The four catalog sections read as the textbook's Parts. */
const SECTIONS = [
  { key: 'tools', name: 'Design Pipeline', subtitle: 'Transfer function → block diagram → signal-flow graph → stability → controller design → 3D plant' },
  { key: 'analytical', name: 'Analytical Tools', subtitle: 'Solvers, explorers and analysis workbenches' },
  { key: 'simulations', name: 'System Simulations', subtitle: 'Physical systems: circuits, motors, pendulums, optics' },
  { key: 'signals', name: 'Signal Explorations', subtitle: 'Signals, sampling, Fourier, Laplace and z-transforms' },
]

const ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII']

const VIEWS = [
  { key: 'list', label: 'Contents' },
  { key: 'grid', label: 'Cards' },
  { key: 'compact', label: 'Index' },
]

function readViewMode() {
  try {
    const saved = localStorage.getItem('viewMode')
    return VIEWS.some(v => v.key === saved) ? saved : 'list'
  } catch {
    return 'list'
  }
}

/** Group sims by section in catalog order and give each a stable § number. */
function groupBySection(sims) {
  const groups = {}
  for (const sim of sims) {
    const key = sim.section || 'signals'
    if (!groups[key]) groups[key] = []
    groups[key].push(sim)
  }
  for (const key in groups) {
    groups[key].sort((a, b) => (a.section_order || 99) - (b.section_order || 99))
  }
  return SECTIONS
    .map((s, i) => ({ ...s, part: ROMAN[i], partNumber: i + 1, sims: groups[s.key] || [] }))
    .filter(s => s.sims.length > 0)
}

function sectionNumber(partNumber, index) {
  return `${partNumber}.${String(index + 1).padStart(2, '0')}`
}

function ViewToggle({ view, onChange }) {
  return (
    <div className="tb-views" role="group" aria-label="Contents view">
      {VIEWS.map(v => (
        <button
          key={v.key}
          type="button"
          className={`tb-views__btn ${view === v.key ? 'active' : ''}`}
          aria-pressed={view === v.key}
          onClick={() => onChange(v.key)}
        >
          {v.label}
        </button>
      ))}
    </div>
  )
}

function LandingPage() {
  const location = useLocation()
  const [simulations, setSimulations] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [searchTerm, setSearchTerm] = useState('')
  const [selectedSection, setSelectedSection] = useState(null)
  const [viewMode, setViewMode] = useState(readViewMode)

  const handleViewChange = useCallback((mode) => {
    setViewMode(mode)
    try { localStorage.setItem('viewMode', mode) } catch { /* private mode */ }
  }, [])

  useEffect(() => {
    let cancelled = false
    const fetchSimulations = async () => {
      const result = await api.getSimulations()
      if (cancelled) return
      if (result.success) {
        setSimulations(result.data)
      } else {
        setError(result.error || 'Failed to load the contents. Is the backend running?')
      }
      setLoading(false)
    }
    fetchSimulations()
    return () => { cancelled = true }
  }, [])

  // "/#contents" (header link) lands on the contents once they have rendered.
  useEffect(() => {
    if (location.hash !== '#contents' || loading) return
    document.getElementById('contents')?.scrollIntoView({ block: 'start' })
  }, [location.hash, location.key, loading])

  // § numbers come from the full catalog so they stay put while filtering.
  const allSections = useMemo(() => groupBySection(simulations), [simulations])
  const numberById = useMemo(() => {
    const map = {}
    allSections.forEach(sec => sec.sims.forEach((sim, i) => {
      map[sim.id] = sectionNumber(sec.partNumber, i)
    }))
    return map
  }, [allSections])

  const filteredSimulations = useMemo(() => {
    const term = searchTerm.trim().toLowerCase()
    return simulations.filter((sim) => {
      const matchesSearch = !term ||
        sim.name.toLowerCase().includes(term) ||
        sim.description.toLowerCase().includes(term) ||
        sim.tags?.some(tag => tag.toLowerCase().includes(term))
      const matchesSection = !selectedSection || (sim.section || 'signals') === selectedSection
      return matchesSearch && matchesSection
    })
  }, [simulations, searchTerm, selectedSection])

  const groupedSections = useMemo(() => groupBySection(filteredSimulations), [filteredSimulations])
  const firstTool = allSections[0]?.sims[0]

  const clearFilters = () => { setSearchTerm(''); setSelectedSection(null) }

  return (
    <div className="landing-page">
      <section className="tb-hero">
        <div className="tb-hero__eyebrow">An interactive textbook · Edition I</div>
        <div className="tb-hero__grid">
          <h1 className="tb-hero__title">
            Signals,<br />
            <em>systems</em>,<br />
            &amp; control<span className="stop">.</span>
          </h1>
          <div>
            <p className="tb-hero__strap">
              A textbook you can <span className="pop">poke at</span>. Every idea comes with a
              tool, from transfer functions and block diagrams to Bode plots, root loci and
              3D plants, running entirely in your browser.
            </p>
            <div className="tb-hero__ctas">
              <a className="tb-btn tb-btn--primary" href="#contents"
                onClick={(e) => { e.preventDefault(); document.getElementById('contents')?.scrollIntoView({ behavior: 'smooth', block: 'start' }) }}>
                Browse the contents ↓
              </a>
              {firstTool && (
                <Link className="tb-btn tb-btn--ghost" to={`/simulation/${firstTool.id}`}>
                  Start with §1.01 →
                </Link>
              )}
            </div>
          </div>
        </div>
        <div className="tb-hero__byline">
          <div className="rule" />
          <div className="label">By Shreyas Reddy</div>
          <div className="rule rule--flex" />
          <div className="label">
            {allSections.length || SECTIONS.length} parts · {simulations.length || '—'} tools
          </div>
        </div>
      </section>

      <section id="contents" className="tb-contents" aria-labelledby="contents-title">
        <div className="tb-contents__head">
          <h2 id="contents-title" className="tb-contents__title">Contents.</h2>
          <div className="tb-contents__meta" aria-live="polite">
            {loading ? 'Loading…' : `Showing ${filteredSimulations.length} of ${simulations.length} tools`}
          </div>
        </div>

        <div className="tb-toolbar">
          <label className="tb-search">
            <span className="tb-search__label">Find</span>
            <input
              type="search"
              placeholder="bode, z-transform, pendulum…"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              aria-label="Search the tools"
            />
            {searchTerm && (
              <button type="button" className="tb-search__clear" onClick={() => setSearchTerm('')} aria-label="Clear search">
                clear
              </button>
            )}
          </label>
          <div className="tb-parts" role="group" aria-label="Filter by part">
            <button
              type="button"
              className={`tb-parts__btn ${!selectedSection ? 'active' : ''}`}
              aria-pressed={!selectedSection}
              onClick={() => setSelectedSection(null)}
            >
              All
            </button>
            {SECTIONS.map((sec, i) => (
              <button
                key={sec.key}
                type="button"
                className={`tb-parts__btn ${selectedSection === sec.key ? 'active' : ''}`}
                aria-pressed={selectedSection === sec.key}
                onClick={() => setSelectedSection(selectedSection === sec.key ? null : sec.key)}
              >
                <span className="tb-parts__num">{ROMAN[i]}</span> {sec.name}
              </button>
            ))}
          </div>
          <ViewToggle view={viewMode} onChange={handleViewChange} />
        </div>

        {error ? (
          <div className="tb-empty" role="alert">
            <p>{error}</p>
            <button type="button" className="tb-btn tb-btn--ghost" onClick={() => window.location.reload()}>Try again</button>
          </div>
        ) : loading ? (
          <div className="tb-loading" aria-busy="true">
            {Array.from({ length: 8 }).map((_, i) => <div key={i} className="tb-loading__row" />)}
          </div>
        ) : filteredSimulations.length === 0 ? (
          <div className="tb-empty">
            <p>No tool matches “{searchTerm}”{selectedSection ? ' in this part' : ''}.</p>
            <button type="button" className="tb-btn tb-btn--ghost" onClick={clearFilters}>Clear filters</button>
          </div>
        ) : (
          <div className={`tb-contents__body view-${viewMode}`}>
            {groupedSections.map((section) => (
              <div key={section.key} className="tb-part">
                <div className="tb-part__head">
                  <span className="tb-part__num">Part {section.part}</span>
                  <span className="tb-part__title">{section.name}<span className="stop">.</span></span>
                  <span className="tb-part__count">{section.sims.length} {section.sims.length === 1 ? 'tool' : 'tools'}</span>
                </div>
                <p className="tb-part__sub">{section.subtitle}</p>
                <div className="tb-part__items">
                  {section.sims.map((sim) => (
                    <SimulationCard
                      key={sim.id}
                      id={sim.id}
                      number={numberById[sim.id]}
                      name={sim.name}
                      description={sim.description}
                      category={sim.category}
                      viewMode={viewMode}
                    />
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  )
}

export default LandingPage
