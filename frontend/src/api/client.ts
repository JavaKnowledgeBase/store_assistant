const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export async function getHealth(): Promise<{ status: string }> {
  const response = await fetch(`${API_BASE_URL}/health`);
  if (!response.ok) throw new Error("Health check failed");
  return response.json();
}

export async function getRecommendations(): Promise<Array<{ id: string; title: string; action: string; confidence: number }>> {
  const response = await fetch(`${API_BASE_URL}/api/v1/recommendations`);
  if (!response.ok) throw new Error("Failed to load recommendations");
  return response.json();
}
