import React from 'react'
import { Link } from 'react-router-dom'

/**
 * One tool in the home-page contents. Three presentations:
 *   list    — a table-of-contents row: § number, name, dotted leader, category
 *   grid    — a hairline-ruled card with the description
 *   compact — a name-only index entry
 */
function SimulationCard({ id, number, name, description, category, viewMode }) {
  const to = `/simulation/${id}`

  if (viewMode === 'compact') {
    return (
      <Link to={to} className="tb-index-entry" title={description}>
        <span className="tb-index-entry__num">§{number}</span>
        <span className="tb-index-entry__name">{name}</span>
      </Link>
    )
  }

  if (viewMode === 'grid') {
    return (
      <Link to={to} className="tb-card">
        <div className="tb-card__eyebrow">
          <span className="tb-card__num">§{number}</span>
          <span className="tb-card__cat">{category}</span>
        </div>
        <h3 className="tb-card__title">{name}</h3>
        <p className="tb-card__desc">{description}</p>
        <span className="tb-card__open">Open →</span>
      </Link>
    )
  }

  return (
    <Link to={to} className="tb-row" title={description}>
      <span className="tb-row__num">§{number}</span>
      <span className="tb-row__name">{name}</span>
      <span className="tb-row__leader" aria-hidden="true" />
      <span className="tb-row__cat">{category}</span>
    </Link>
  )
}

export default SimulationCard
