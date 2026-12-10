import { useEffect, useState } from 'react'
import './App.css'
import Login from './Login'
import HeartFailureReadmissions from './HeartFailureReadmissions'
import AskQuestion from './AskQuestion'

function App() {
  const [user, setUser] = useState(null)
  const [checking, setChecking] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    fetch('/api/me')
      .then(response => response.ok ? response.json() : null)
      .then(data => setUser(data))
      .catch(() => setUser(null))
      .finally(() => setChecking(false))
  }, [])

  async function handleLogout() {
    setError('')

    try {
      const response = await fetch('/api/logout', {
        method: 'POST'
      })

      if (!response.ok) {
        throw new Error('Logout failed')
      }

      setUser(null)
    } catch (err) {
      setError(err.message)
    }
  }

  if (checking) {
    return <p>Loading...</p>
  }

  if (!user) {
    return <Login onLogin={setUser} />
  }

  return (
    <>
      {error && <p>{error}</p>}
      <Dashboard user={user} onLogout={handleLogout} />
    </>
  )
}

function Dashboard({ user, onLogout }) {
  const [page, setPage] = useState('ratings')
  const [state, setState] = useState('ME')
  const [states, setStates] = useState([])
  const [hospitals, setHospitals] = useState([])
  const [unratedHospitals, setUnratedHospitals] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    fetch('/api/states')
      .then(response => {
        if (!response.ok) {
          throw new Error('Failed to load states')
        }
        return response.json()
      })
      .then(data => setStates(data.states))
      .catch(error => console.error(error))
  }, [])

  useEffect(() => {
    if (page === 'readmissions' || page === 'ask') {
      return
    }

    setLoading(true)
    setError('')

    const url = page === 'ratings'
      ? '/api/hospitals/maine/five-star'
      : `/api/hospitals/locations?state=${state}`

    fetch(url)
      .then(response => {
        if (!response.ok) {
          throw new Error('Failed to load hospitals')
        }
        return response.json()
      })
      .then(data => {
        setHospitals(data.hospitals)
        setUnratedHospitals(data.unrated_hospitals || [])
      })
      .catch(err => setError(err.message))
      .finally(() => setLoading(false))
  }, [page, state])

  return (
    <main>
      <h1>Hospital Quality Dashboard</h1>

      <p>Welcome, {user.username}</p>
      <button onClick={onLogout}>Logout</button>

      <nav>
        <button onClick={() => setPage('ratings')}>
          S1 Hospital Ratings
        </button>
        <button onClick={() => setPage('readmissions')}>
          S2 Heart Failure Readmissions
        </button>
        <button onClick={() => setPage('locations')}>
          S6 Hospital Locations
        </button>
        <button onClick={() => setPage('ask')}>
          S5 Ask a Question
        </button>
      </nav>

      {page === 'ask' ? (
        <AskQuestion />
      ) : page === 'readmissions' ? (
        <HeartFailureReadmissions />
      ) : (
      <>
      {page === 'ratings' ? (
        <>
          <h2>S1: Maine Five-Star Hospitals</h2>
          <p>Which hospitals in Maine have a five-star rating?</p>
        </>
      ) : (
        <>
          <h2>S6: Hospital Locations</h2>
          <p>Find hospitals by state.</p>

          <label htmlFor="state">Select State: </label>
          <select
            id="state"
            value={state}
            onChange={event => setState(event.target.value)}
          >
            {states.map(item => (
              <option key={item.state} value={item.state}>
                {item.state} ({item.hospital_count} hospitals)
              </option>
            ))}
          </select>
        </>
      )}

      {loading && <p>Loading hospitals...</p>}
      {error && <p>Error: {error}</p>}

      {!loading && !error && (
        <>
          <p>Results found: {hospitals.length}</p>

          <table>
            <thead>
              <tr>
                <th>Hospital Name</th>
                <th>City</th>
                <th>State</th>
                {page === 'ratings' ? (
                  <th>Rating</th>
                ) : (
                  <>
                    <th>Address</th>
                    <th>ZIP Code</th>
                  </>
                )}
              </tr>
            </thead>

            <tbody>
              {hospitals.map(hospital => (
                <tr key={hospital.facility_id || hospital.facility_name}>
                  <td>{hospital.facility_name}</td>
                  <td>{hospital.city}</td>
                  <td>{hospital.state}</td>

                  {page === 'ratings' ? (
                    <td>{hospital.overall_rating} / 5</td>
                  ) : (
                    <>
                      <td>{hospital.address}</td>
                      <td>{hospital.zip_code}</td>
                    </>
                  )}
                </tr>
              ))}
            </tbody>
          </table>

          {page === 'ratings' && (
            <>
              <h2>Maine Hospitals Without Ratings</h2>
              <p>Hospitals without an overall star rating: {unratedHospitals.length}</p>

              <table>
                <thead>
                  <tr>
                    <th>Hospital Name</th>
                    <th>City</th>
                    <th>CMS Footnote</th>
                  </tr>
                </thead>
                <tbody>
                  {unratedHospitals.map(hospital => (
                    <tr key={hospital.facility_name}>
                      <td>{hospital.facility_name}</td>
                      <td>{hospital.city}</td>
                      <td>
                        {{
                          '5': 'Results are not available for this reporting period.',
                          '16': 'There are too few measures or measure groups reported to calculate a star rating or measure group score.',
                          '19': 'Data are shown only for hospitals that participate in the Inpatient Quality Reporting (IQR) and Outpatient Quality Reporting (OQR) programs.'
                        }[hospital.rating_footnote] || 'Reason not available'}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </>
          )}
        </>
      )}
      </>
      )}
    </main>
  )
}

export default App