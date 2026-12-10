/**
 * App.jsx
 *
 * Main application component: textbook top nav, routes, Hub panel and footer.
 */

import React, { useEffect, useState, useCallback, useRef } from 'react'
import { Routes, Route, Link, useLocation } from 'react-router-dom'
import LandingPage from './pages/LandingPage'
import SimulationPage from './pages/SimulationPage'
import ErrorBoundary from './components/ErrorBoundary'
import KeyboardShortcutsModal, { useKeyboardShortcuts } from './components/KeyboardShortcuts'
import { HubProvider } from './contexts/HubContext'
import HubButton from './components/HubButton'
import HubPanel from './components/HubPanel'

function App() {
  const [showShortcuts, setShowShortcuts] = useState(false);
  const [hubOpen, setHubOpen] = useState(false);
  const [scrolled, setScrolled] = useState(false);

  const toggleHub = useCallback(() => setHubOpen(prev => !prev), []);

  // Single textbook theme: index.html pins data-theme before first paint.

  // Publish the sticky header's height as --header-height so sticky content
  // (e.g. the simulation control panel) can sit below it instead of under it.
  const headerRef = useRef(null);
  useEffect(() => {
    const header = headerRef.current;
    if (!header) return undefined;
    const root = document.documentElement;
    const publish = () => root.style.setProperty('--header-height', `${Math.ceil(header.getBoundingClientRect().height)}px`);
    publish();
    if (typeof ResizeObserver === 'undefined') {
      window.addEventListener('resize', publish);
      return () => window.removeEventListener('resize', publish);
    }
    const observer = new ResizeObserver(publish);
    observer.observe(header);
    return () => observer.disconnect();
  }, []);

  // Scroll to top on route change
  const location = useLocation();
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [location.pathname]);

  // Header shadow on scroll
  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 20);
    window.addEventListener('scroll', onScroll, { passive: true });
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  // Global keyboard shortcuts (R / Space / Esc are page-level, see SimulationPage)
  useKeyboardShortcuts({
    onShowShortcuts: useCallback(() => setShowShortcuts(prev => !prev), []),
  });

  return (
    <HubProvider>
    <div className="app">

      {/* Skip to main content link for accessibility */}
      <a href="#main-content" className="skip-link">
        Skip to main content
      </a>

      <header ref={headerRef} className={`app-header ${scrolled ? 'scrolled' : ''}`}>
        <Link to="/" className="logo" aria-label="SCOPE home">
          <span className="wordmark">SCOPE</span>
          <span className="wordmark__sub">/ Signals, Systems &amp; Control</span>
        </Link>
        <nav className="nav-links" role="navigation" aria-label="Main navigation">
          <Link to="/#contents" className="nav-text-link">Contents</Link>
          <div className="header-toolbar">
            <HubButton isOpen={hubOpen} onToggle={toggleHub} />
            <button
              className="toolbar-button kbd-button"
              onClick={() => setShowShortcuts(true)}
              aria-label="Keyboard shortcuts"
              title="Keyboard shortcuts (?)"
            >
              ?
            </button>
          </div>
        </nav>
      </header>

      <main id="main-content" className="app-main" role="main" tabIndex={-1}>
        <ErrorBoundary>
          <Routes>
            <Route path="/" element={<LandingPage />} />
            <Route path="/simulation/:id" element={<SimulationPage />} />
          </Routes>
        </ErrorBoundary>
      </main>

      {/* Keyboard shortcuts modal */}
      <KeyboardShortcutsModal
        isOpen={showShortcuts}
        onClose={() => setShowShortcuts(false)}
      />

      {/* Hub panel */}
      <HubPanel isOpen={hubOpen} onClose={() => setHubOpen(false)} />

      <footer className="app-footer" role="contentinfo">
        <div className="footer-content">
          <span className="footer-wordmark">SCOPE</span>
          <span className="footer-sep">·</span>
          <span className="footer-tagline">An interactive textbook of signals, systems &amp; control</span>
          <span className="footer-sep">·</span>
          <span>Made by Shreyas Reddy</span>
        </div>
      </footer>
    </div>
    </HubProvider>
  )
}

export default App
