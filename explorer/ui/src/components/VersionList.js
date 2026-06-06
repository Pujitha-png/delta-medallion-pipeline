import React from "react";

function VersionList({ versions, selectedVersion, onVersionChange }) {
  return (
    <div className="version-list">
      <h3>📅 Versions</h3>
      <div className="versions-scroll">
        {versions.map((version) => (
          <button
            key={version.version}
            className={`version-button ${
              selectedVersion === version.version ? "active" : ""
            }`}
            onClick={() => onVersionChange(version.version)}
            title={new Date(version.timestamp).toLocaleString()}
          >
            <span className="version-number">v{version.version}</span>
            <span className="version-op">{version.operation}</span>
            <span className="version-time">
              {new Date(version.timestamp).toLocaleDateString()}
            </span>
          </button>
        ))}
      </div>
    </div>
  );
}

export default VersionList;
