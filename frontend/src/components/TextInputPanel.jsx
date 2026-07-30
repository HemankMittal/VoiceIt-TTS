import { useRef } from "react";

const MAX_LENGTH = 5000;

export default function TextInputPanel({ textInput, setTextInput, onSubmit, disabled }) {
  const fileInputRef = useRef(null);
  const length = textInput.length;
  const overLimit = length > MAX_LENGTH;
  const isEmpty = textInput.trim().length === 0;

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const extension = file.name.split('.').pop().toLowerCase();
    if (extension !== 'txt' && extension !== 'md') {
      alert("Unsupported file type. Please upload a .txt or .md file.");
      return;
    }

    const reader = new FileReader();
    reader.onload = (event) => {
      setTextInput(event.target.result);
    };
    reader.readAsText(file);
  };

  return (
    <div className="panel text-input-panel">
      <div className="text-input-header">
        <label htmlFor="text-input">Enter text or import a document</label>
        <button
          type="button"
          className="import-btn"
          onClick={() => fileInputRef.current.click()}
          disabled={disabled}
        >
          Import Document (.md, .txt)
        </button>
        <input
          type="file"
          ref={fileInputRef}
          onChange={handleFileChange}
          accept=".txt,.md"
          style={{ display: "none" }}
        />
      </div>
      <textarea
        id="text-input"
        rows={8}
        placeholder="Type, paste, or import your markdown/text here..."
        value={textInput}
        onChange={(e) => setTextInput(e.target.value)}
        disabled={disabled}
      />
      <div className="text-input-footer">
        <span className={`char-counter ${overLimit ? "over-limit" : ""}`}>
          {length} / {MAX_LENGTH}
        </span>
        <button
          onClick={onSubmit}
          disabled={disabled || isEmpty || overLimit}
        >
          Convert to Speech
        </button>
      </div>
    </div>
  );
}
