import { useState } from 'react'

const MAX_COLUMNS = 10
const MAX_ROWS = 30

type Props = {
  onInsert: (columns: number, rows: number) => void
}

function upTo(max: number) {
  return Array.from({ length: max }, (_, i) => (
    <option key={i + 1} value={i + 1}>
      {i + 1}
    </option>
  ))
}

/** Picks how many columns and rows a table to insert into the Markdown being written has. */
export function AddTable({ onInsert }: Props) {
  const [adding, setAdding] = useState(false)
  const [columns, setColumns] = useState(3)
  const [rows, setRows] = useState(3)

  if (!adding) {
    return (
      <p className="note">
        <button type="button" className="secondary" onClick={() => setAdding(true)}>
          Add table
        </button>{' '}
        with the columns and rows you choose, to fill in.
      </p>
    )
  }
  return (
    <div className="add-table" role="group" aria-label="Add a table">
      <label>
        Columns
        <select value={columns} onChange={(e) => setColumns(Number(e.target.value))} autoFocus>
          {upTo(MAX_COLUMNS)}
        </select>
      </label>
      <label>
        Rows, below the headings
        <select value={rows} onChange={(e) => setRows(Number(e.target.value))}>
          {upTo(MAX_ROWS)}
        </select>
      </label>
      <div className="actions">
        <button
          type="button"
          onClick={() => {
            onInsert(columns, rows)
            setAdding(false)
          }}
        >
          Insert
        </button>
        <button type="button" className="secondary" onClick={() => setAdding(false)}>
          Cancel
        </button>
      </div>
    </div>
  )
}
