import { useState } from 'react'

const EXAMPLES = [
  'How many hospitals are in Maine?',
  'Which Maine hospitals have a 5-star rating?',
  'Which Maine hospital has the lowest heart failure readmission ratio?'
]

function formatValue(value) {
  if (value === null || value === undefined || value === '') {
    return 'Not available'
  }
  return String(value)
}

function AskQuestion() {
  const [question, setQuestion] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function ask(event) {
    event.preventDefault()
    setLoading(true)
    setError('')
    setResult(null)

    try {
      const response = await fetch('/api/ask', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question })
      })
      const body = await response.json().catch(() => ({}))

      if (!response.ok) {
        throw new Error(body.detail || 'Something went wrong. Please try again.')
      }
      setResult(body)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <>
      <h2>S5: Ask About Maine Hospitals</h2>
      <p>
        Ask a question in plain English about hospital star ratings and heart
        failure readmissions. If the data can't answer it, we say so instead
        of guessing.
      </p>

      <form onSubmit={ask}>
        <label htmlFor="question">Your question: </label>
        <input
          id="question"
          type="text"
          size="60"
          maxLength={500}
          value={question}
          onChange={event => setQuestion(event.target.value)}
          placeholder={EXAMPLES[0]}
        />
        <button type="submit" disabled={loading || !question.trim()}>
          {loading ? 'Thinking...' : 'Ask'}
        </button>
      </form>

      <p>
        Try:{' '}
        {EXAMPLES.map(example => (
          <button key={example} type="button" onClick={() => setQuestion(example)}>
            {example}
          </button>
        ))}
      </p>

      {error && <p role="alert">Error: {error}</p>}

      {result && (
        <section aria-live="polite">
          {result.message && <p><strong>{result.message}</strong></p>}
          {result.reason && <p>Why: {result.reason}</p>}

          {result.answered && result.rows.length > 0 && (
            <>
              <table>
                <thead>
                  <tr>
                    {result.columns.map(column => (
                      <th key={column}>{column}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {result.rows.map((row, index) => (
                    <tr key={index}>
                      {row.map((value, column) => (
                        <td key={column}>{formatValue(value)}</td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
              {result.truncated && <p>Showing the first 100 rows.</p>}
            </>
          )}

          {result.sql && (
            <details>
              <summary>SQL used</summary>
              <pre>{result.sql}</pre>
            </details>
          )}
        </section>
      )}
    </>
  )
}

export default AskQuestion
