import React, { useState, useEffect } from "react";
import axios from "axios";
import "./App.css";
import TableSelector from "./components/TableSelector";
import VersionList from "./components/VersionList";
import VersionMetadata from "./components/VersionMetadata";
import QueryExecutor from "./components/QueryExecutor";

function App() {
  const [selectedTable, setSelectedTable] = useState("silver");
  const [selectedVersion, setSelectedVersion] = useState(null);
  const [versions, setVersions] = useState([]);
  const [metadata, setMetadata] = useState(null);
  const [queryResults, setQueryResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Fetch versions when table changes
  useEffect(() => {
    fetchVersions(selectedTable);
  }, [selectedTable]);

  // Fetch metadata when version changes
  useEffect(() => {
    if (selectedVersion !== null) {
      fetchMetadata(selectedTable, selectedVersion);
    }
  }, [selectedVersion, selectedTable]);

  const fetchVersions = async (tableName) => {
    setLoading(true);
    setError(null);
    try {
      const response = await axios.get(
        `/api/tables/${tableName}/versions`
      );
      setVersions(response.data);
      if (response.data.length > 0) {
        setSelectedVersion(response.data[0].version);
      }
    } catch (err) {
      setError(`Failed to fetch versions: ${err.message}`);
      setVersions([]);
    } finally {
      setLoading(false);
    }
  };

  const fetchMetadata = async (tableName, versionId) => {
    setLoading(true);
    setError(null);
    try {
      const response = await axios.get(
        `/api/tables/${tableName}/versions/${versionId}`
      );
      setMetadata(response.data);
    } catch (err) {
      setError(`Failed to fetch metadata: ${err.message}`);
      setMetadata(null);
    } finally {
      setLoading(false);
    }
  };

  const handleExecuteQuery = async (query, version) => {
    setLoading(true);
    setError(null);
    try {
      const response = await axios.post(
        `/api/tables/${selectedTable}/query`,
        { query, version }
      );
      setQueryResults(response.data);
    } catch (err) {
      setError(`Query failed: ${err.message}`);
      setQueryResults(null);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <header className="app-header">
        <h1>🏔️ Delta Lakehouse Explorer</h1>
        <p>Explore Bronze, Silver, and Corrected tables with time travel</p>
      </header>

      <div className="app-container">
        <div className="sidebar">
          <TableSelector
            selectedTable={selectedTable}
            onTableChange={setSelectedTable}
          />
          
          {loading && <div className="loading">Loading...</div>}
          
          {versions.length > 0 && (
            <VersionList
              versions={versions}
              selectedVersion={selectedVersion}
              onVersionChange={setSelectedVersion}
            />
          )}
        </div>

        <div className="main-content">
          {error && (
            <div className="error-message">
              <strong>⚠️ Error:</strong> {error}
            </div>
          )}

          {metadata && (
            <VersionMetadata
              metadata={metadata}
              tableName={selectedTable}
              versionId={selectedVersion}
            />
          )}

          <QueryExecutor
            tableName={selectedTable}
            selectedVersion={selectedVersion}
            onExecuteQuery={handleExecuteQuery}
            results={queryResults}
            isLoading={loading}
          />
        </div>
      </div>
    </div>
  );
}

export default App;
