import { useEffect, useState } from 'react'
import './App.css'

function App() {
  const [page, setPage] = useState('ratings')
  const [state, setState] = useState('ME')
  const [states, setStates] = useState([])
  const [hospitals, setHospitals] = useState([])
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
      .then(data => setHospitals(data.hospitals))
      .catch(err => setError(err.message))
      .finally(() => setLoading(false))
  }, [page, state])

  return (
    <main>
      <h1>Hospital Quality Dashboard</h1>

      <nav>
        <button onClick={() => setPage('ratings')}>
          S1 Hospital Ratings
        </button>
        <button onClick={() => setPage('locations')}>
          S6 Hospital Locations
        </button>
      </nav>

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
        </>
      )}
    </main>
  )
}

export default App
