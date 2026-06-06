import React, { useState } from "react";

function QueryExecutor({
  tableName,
  selectedVersion,
  onExecuteQuery,
  results,
  isLoading,
}) {
  const [query, setQuery] = useState(
    "SELECT type, COUNT(*) as count FROM table GROUP BY type ORDER BY count DESC LIMIT 10"
  );
  const [localVersion, setLocalVersion] = useState(selectedVersion);

  const handleExecute = () => {
    onExecuteQuery(query, localVersion !== null ? localVersion : undefined);
  };

  return (
    <div className="query-executor">
      <h2>🔍 SQL Query Executor</h2>

      <div className="query-input-section">
        <label htmlFor="query">Query (use "table" as placeholder):</label>
        <textarea
          id="query"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="SELECT * FROM table LIMIT 10"
          rows={6}
        />

        <div className="query-controls">
          <label htmlFor="version">
            Version:
            <input
              id="version"
              type="number"
              value={localVersion !== null ? localVersion : ""}
              onChange={(e) => setLocalVersion(parseInt(e.target.value))}
              placeholder="Leave empty for latest"
            />
          </label>
          <button
            onClick={handleExecute}
            disabled={isLoading}
            className="execute-button"
          >
            {isLoading ? "Executing..." : "Execute Query"}
          </button>
        </div>
      </div>

      {results && (
        <div className="query-results">
          <h3>Results ({results.length} rows)</h3>
          {results.length === 0 ? (
            <p>No results returned</p>
          ) : (
            <div className="results-table">
              <table>
                <thead>
                  <tr>
                    {Object.keys(results[0]).map((key) => (
                      <th key={key}>{key}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {results.map((row, idx) => (
                    <tr key={idx}>
                      {Object.values(row).map((val, i) => (
                        <td key={i}>{String(val)}</td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default QueryExecutor;
