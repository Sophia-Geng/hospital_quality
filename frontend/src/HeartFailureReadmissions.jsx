import { useEffect, useState } from 'react'

const NOT_INCLUDED_REASONS = {
  'Critical Access Hospitals':
    'Critical access hospitals are not part of the Hospital Readmissions Reduction Program.',
  'Psychiatric':
    'Psychiatric hospitals are not part of the Hospital Readmissions Reduction Program.',
  'Acute Care - Veterans Administration':
    'VA hospitals are not part of the Hospital Readmissions Reduction Program.'
}

function formatDate(value) {
  return value ? new Date(`${value}T00:00:00`).toLocaleDateString('en-US') : ''
}

function HeartFailureReadmissions() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    fetch('/api/hospitals/maine/heart-failure-readmissions')
      .then(response => {
        if (!response.ok) {
          throw new Error('Failed to load readmission data')
        }
        return response.json()
      })
      .then(setData)
      .catch(err => setError(err.message))
      .finally(() => setLoading(false))
  }, [])

  const period = data?.hospitals.length
    ? `${formatDate(data.hospitals[0].start_date)} – ${formatDate(data.hospitals[0].end_date)}`
    : ''

  return (
    <>
      <h2>S2: Heart Failure Readmissions in Maine</h2>
      <p>
        Maine hospitals ordered from best to worst on 30-day heart failure
        readmissions. An excess readmission ratio below 1 means the hospital
        readmits heart failure patients less often than expected.
      </p>

      {loading && <p>Loading hospitals...</p>}
      {error && <p>Error: {error}</p>}

      {!loading && !error && data && (
        <>
          <p>
            Results found: {data.count} ({data.better_than_expected_count} better
            than expected){period && `. Data period: ${period}`}
          </p>

          <p>
            <a
              href="/api/hospitals/maine/heart-failure-readmissions/export"
              download
            >
              Download CSV
            </a>
          </p>

          {data.count === 0 && (
            <p>No heart failure readmission data available.</p>
          )}

          <table>
            <thead>
              <tr>
                <th>Rank</th>
                <th>Hospital Name</th>
                <th>City</th>
                <th>Excess Readmission Ratio</th>
                <th>Predicted Rate</th>
                <th>Expected Rate</th>
                <th>Better Than Expected</th>
              </tr>
            </thead>
            <tbody>
              {data.hospitals.map((hospital, index) => (
                <tr key={hospital.facility_id}>
                  <td>{index + 1}</td>
                  <td>{hospital.facility_name}</td>
                  <td>{hospital.city}</td>
                  <td>
                    {hospital.excess_readmission_ratio?.toFixed(4) ?? 'N/A'}
                  </td>
                  <td>
                    {hospital.predicted_readmission_rate == null
                      ? 'N/A'
                      : `${hospital.predicted_readmission_rate.toFixed(2)}%`}
                  </td>
                  <td>
                    {hospital.expected_readmission_rate == null
                      ? 'N/A'
                      : `${hospital.expected_readmission_rate.toFixed(2)}%`}
                  </td>
                  <td>{hospital.better_than_expected ? '✅ Yes' : 'No'}</td>
                </tr>
              ))}
            </tbody>
          </table>

          <h2>Maine Hospitals Without Heart Failure Data</h2>
          <p>Hospitals not included: {data.not_included_count}</p>

          <table>
            <thead>
              <tr>
                <th>Hospital Name</th>
                <th>City</th>
                <th>Reason</th>
              </tr>
            </thead>
            <tbody>
              {data.not_included_hospitals.map(hospital => (
                <tr key={hospital.facility_id}>
                  <td>{hospital.facility_name}</td>
                  <td>{hospital.city}</td>
                  <td>
                    {NOT_INCLUDED_REASONS[hospital.hospital_type] ||
                      'No heart failure readmission ratio was reported for this hospital.'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      )}
    </>
  )
}

export default HeartFailureReadmissions