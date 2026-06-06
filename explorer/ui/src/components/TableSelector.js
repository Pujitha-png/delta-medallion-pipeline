import React from "react";

function TableSelector({ selectedTable, onTableChange }) {
  const tables = ["bronze", "silver", "silver_corrected"];

  return (
    <div className="table-selector">
      <h3>📊 Tables</h3>
      <div className="table-list">
        {tables.map((table) => (
          <button
            key={table}
            className={`table-button ${selectedTable === table ? "active" : ""}`}
            onClick={() => onTableChange(table)}
          >
            {table}
          </button>
        ))}
      </div>
    </div>
  );
}

export default TableSelector;
