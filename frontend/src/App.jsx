import { useEffect, useState } from 'react'
import { BrowserRouter, Link, Navigate, NavLink, Route, Routes } from 'react-router-dom'
import { api } from './api.js'
import Ambulance from './pages/Ambulance.jsx'
import Dashboard from './pages/Dashboard.jsx'
import Dispatcher from './pages/Dispatcher.jsx'
import ER from './pages/ER.jsx'
import Hospital from './pages/Hospital.jsx'
import Login from './pages/Login.jsx'
import Prepositioning from './pages/Prepositioning.jsx'
import Transfers from './pages/Transfers.jsx'

const screens = [
  { path: '/dispatcher', label: 'Dispatcher', Page: Dispatcher },
  { path: '/ambulance', label: 'Ambulance', Page: Ambulance },
  { path: '/hospital', label: 'Hospital', Page: Hospital },
  { path: '/er', label: 'ER', Page: ER },
  { path: '/transfers', label: 'Transfers', Page: Transfers },
  { path: '/dashboard', label: 'Dashboard', Page: Dashboard },
  { path: '/prepositioning', label: 'Pre-positioning', Page: Prepositioning },
]

function BackendStatus() {
  const [status, setStatus] = useState('checking')

  useEffect(() => {
    const check = () =>
      api.get('/health').then(
        () => setStatus('online'),
        () => setStatus('offline'),
      )
    check()
    const timer = setInterval(check, 10000)
    return () => clearInterval(timer)
  }, [])

  return <span className={`status ${status}`}>Backend {status}</span>
}

export default function App() {
  return (
    <BrowserRouter>
      <header className="topbar">
        <Link to="/" className="brand">CityBed</Link>
        <nav>
          {screens.map(({ path, label }) => (
            <NavLink key={path} to={path}>{label}</NavLink>
          ))}
        </nav>
        <BackendStatus />
        <NavLink to="/login">Log in</NavLink>
      </header>
      <main>
        <Routes>
          <Route path="/" element={<Navigate to="/dispatcher" replace />} />
          <Route path="/login" element={<Login />} />
          {screens.map(({ path, Page }) => (
            <Route key={path} path={path} element={<Page />} />
          ))}
          <Route path="*" element={<h1>Page not found</h1>} />
        </Routes>
      </main>
    </BrowserRouter>
  )
}