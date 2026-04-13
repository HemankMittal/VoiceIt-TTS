import { useState, useEffect } from "react";
import TextInputPanel from "./components/TextInputPanel";
import ImageUploadPanel from "./components/ImageUploadPanel";
import AudioPlayer from "./components/AudioPlayer";
import StatusBar from "./components/StatusBar";
import { synthesizeText, ocrAndSynthesize } from "./api";
import "./App.css";

function App() {
  const [mode, setMode] = useState("text");
  const [textInput, setTextInput] = useState("");
  const [imageFile, setImageFile] = useState(null);
  const [imagePreviewUrl, setImagePreviewUrl] = useState("");
  const [audioBlobUrl, setAudioBlobUrl] = useState(null);
  const [status, setStatus] = useState("idle");
  const [errorMessage, setErrorMessage] = useState("");

  // Safety net: revoke blob URL on unmount
  useEffect(() => {
    return () => {
      if (audioBlobUrl) URL.revokeObjectURL(audioBlobUrl);
    };
  }, [audioBlobUrl]);

  const clearAudio = () => {
    if (audioBlobUrl) {
      URL.revokeObjectURL(audioBlobUrl);
      setAudioBlobUrl(null);
    }
    setStatus("idle");
    setErrorMessage("");
  };

  const handleSynthesize = async () => {
    clearAudio();
    setStatus("loading");

    try {
      const blob = await synthesizeText(textInput);
      const url = URL.createObjectURL(blob);
      setAudioBlobUrl(url);
      setStatus("success");
    } catch (err) {
      setStatus("error");
      setErrorMessage(err.message || "Could not reach the server. Please try again.");
    }
  };

  const handleOcrSynthesize = async () => {
    if (!imageFile) return;
    clearAudio();
    setStatus("loading");

    try {
      const blob = await ocrAndSynthesize(imageFile);
      const url = URL.createObjectURL(blob);
      setAudioBlobUrl(url);
      setStatus("success");
    } catch (err) {
      setStatus("error");
      setErrorMessage(err.message || "Could not reach the server. Please try again.");
    }
  };

  const handleModeChange = (newMode) => {
    setMode(newMode);
    clearAudio();
  };

  return (
    <div className="app-container">
      <header className="app-header">
        <h1>VoiceIt</h1>
        <p>Text-to-Speech in your browser</p>
      </header>

      <main>
        <div className="mode-tabs">
          <button
            className={`mode-tab ${mode === "text" ? "active" : ""}`}
            onClick={() => handleModeChange("text")}
          >
            Text Input
          </button>
          <button
            className={`mode-tab ${mode === "image" ? "active" : ""}`}
            onClick={() => handleModeChange("image")}
          >
            Image Upload
          </button>
        </div>

        {mode === "text" ? (
          <TextInputPanel
            textInput={textInput}
            setTextInput={setTextInput}
            onSubmit={handleSynthesize}
            disabled={status === "loading"}
          />
        ) : (
          <ImageUploadPanel
            imageFile={imageFile}
            setImageFile={setImageFile}
            imagePreviewUrl={imagePreviewUrl}
            setImagePreviewUrl={setImagePreviewUrl}
            onSubmit={handleOcrSynthesize}
            disabled={status === "loading"}
          />
        )}

        <StatusBar status={status} errorMessage={errorMessage} />
        <AudioPlayer blobUrl={audioBlobUrl} autoPlay={true} />
      </main>
    </div>
  );
}

export default App;
