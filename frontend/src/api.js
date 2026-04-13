const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export async function synthesizeText(text, lang = "en") {
  const response = await fetch(`${API_BASE_URL}/api/synthesize`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text, lang }),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => null);
    throw new Error(
      error?.detail || `Server error (${response.status})`
    );
  }

  return await response.blob();
}

export async function ocrAndSynthesize(file, lang = "en") {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("lang", lang);

  const response = await fetch(`${API_BASE_URL}/api/ocr-and-synthesize`, {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => null);
    throw new Error(
      error?.detail || `Server error (${response.status})`
    );
  }

  return await response.blob();
}
