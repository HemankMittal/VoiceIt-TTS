const MAX_LENGTH = 5000;

export default function TextInputPanel({ textInput, setTextInput, onSubmit, disabled }) {
  const length = textInput.length;
  const overLimit = length > MAX_LENGTH;
  const isEmpty = textInput.trim().length === 0;

  return (
    <div className="panel text-input-panel">
      <label htmlFor="text-input">Enter text to convert to speech</label>
      <textarea
        id="text-input"
        rows={8}
        placeholder="Type or paste your text here..."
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
