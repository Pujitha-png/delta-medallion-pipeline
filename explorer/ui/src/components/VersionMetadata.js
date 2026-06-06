import React from "react";

function VersionMetadata({ metadata, tableName, versionId }) {
  if (!metadata) return null;

  return (
    <div className="metadata-card">
      <h2>{tableName} - Version {versionId}</h2>
      
      <div className="metadata-section">
        <h3>📈 Statistics</h3>
        <p>
          <strong>Row Count:</strong> {metadata.rowCount.toLocaleString()}
        </p>
      </div>

      <div className="metadata-section">
        <h3>📋 Schema</h3>
        <div className="schema-table">
          <table>
            <thead>
              <tr>
                <th>Column</th>
                <th>Type</th>
              </tr>
            </thead>
            <tbody>
              {Object.entries(metadata.schema).map(([colName, colType]) => (
                <tr key={colName}>
                  <td className="col-name">{colName}</td>
                  <td className="col-type">{colType}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

export default VersionMetadata;
