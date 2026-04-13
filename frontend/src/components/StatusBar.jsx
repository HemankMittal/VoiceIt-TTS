export default function StatusBar({ status, errorMessage }) {
  if (status === "idle") return null;

  return (
    <div className={`status-bar status-${status}`} role="status" aria-live="polite">
      {status === "loading" && (
        <span className="spinner" aria-label="Loading">
          Converting...
        </span>
      )}
      {status === "success" && <span>Audio ready!</span>}
      {status === "error" && (
        <span>{errorMessage || "Something went wrong."}</span>
      )}
    </div>
  );
}
