import React, { useEffect, useState } from "react";
import { KpiCard } from "./components/KpiCard";
import { getHealth, getRecommendations } from "./api/client";
import "./styles.css";

type Recommendation = {
  id: string;
  title: string;
  action: string;
  confidence: number;
};

export default function App(): React.JSX.Element {
  const [health, setHealth] = useState("unknown");
  const [recommendations, setRecommendations] = useState<Recommendation[]>([]);

  useEffect(() => {
    getHealth().then((data) => setHealth(data.status)).catch(() => setHealth("down"));
    getRecommendations().then(setRecommendations).catch(() => setRecommendations([]));
  }, []);

  return (
    <main className="page">
      <header>
        <h1>Business Assistant - Retail OS</h1>
        <p>Enterprise Retail Intelligence starter dashboard</p>
      </header>

      <section className="kpi-grid">
        <KpiCard label="Platform Health" value={health} note="Backend service status" />
        <KpiCard label="Open Alerts" value={String(recommendations.length)} note="Template recommendation feed" />
        <KpiCard label="Forecast Window" value="14 days" note="Replace with model output" />
      </section>

      <section className="panel">
        <h2>Recommended Actions</h2>
        <ul>
          {recommendations.map((item) => (
            <li key={item.id}>
              <strong>{item.title}</strong>
              <p>{item.action}</p>
              <small>Confidence: {Math.round(item.confidence * 100)}%</small>
            </li>
          ))}
        </ul>
      </section>
    </main>
  );
}
