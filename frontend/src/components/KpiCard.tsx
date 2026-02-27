import React from "react";

type Props = {
  label: string;
  value: string;
  note?: string;
};

export function KpiCard({ label, value, note }: Props): React.JSX.Element {
  return (
    <div className="kpi-card">
      <p className="kpi-label">{label}</p>
      <p className="kpi-value">{value}</p>
      {note ? <p className="kpi-note">{note}</p> : null}
    </div>
  );
}
