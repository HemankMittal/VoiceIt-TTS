import { useCallback } from "react";
import { useDropzone } from "react-dropzone";

const ACCEPTED_TYPES = {
  "image/jpeg": [".jpg", ".jpeg"],
  "image/png": [".png"],
  "image/webp": [".webp"],
};
const MAX_SIZE = 10 * 1024 * 1024; // 10MB

export default function ImageUploadPanel({
  imageFile,
  setImageFile,
  imagePreviewUrl,
  setImagePreviewUrl,
  onSubmit,
  disabled,
}) {
  const onDrop = useCallback(
    (acceptedFiles, rejectedFiles) => {
      if (rejectedFiles.length > 0) {
        const err = rejectedFiles[0].errors[0];
        if (err.code === "file-too-large") {
          alert("File size exceeds 10MB limit.");
        } else if (err.code === "file-invalid-type") {
          alert("Unsupported file type. Please upload JPG, PNG, or WEBP.");
        }
        return;
      }

      if (acceptedFiles.length > 0) {
        const file = acceptedFiles[0];
        setImageFile(file);

        // Revoke previous preview URL
        if (imagePreviewUrl) URL.revokeObjectURL(imagePreviewUrl);
        setImagePreviewUrl(URL.createObjectURL(file));
      }
    },
    [setImageFile, setImagePreviewUrl, imagePreviewUrl]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: ACCEPTED_TYPES,
    maxSize: MAX_SIZE,
    multiple: false,
    disabled,
  });

  return (
    <div className="panel image-upload-panel">
      <label>Upload an image containing text</label>
      <div
        {...getRootProps()}
        className={`dropzone ${isDragActive ? "drag-active" : ""}`}
      >
        <input {...getInputProps()} />
        {isDragActive ? (
          <p>Drop the image here...</p>
        ) : (
          <p>Drag & drop an image here, or click to select</p>
        )}
      </div>

      {imagePreviewUrl && (
        <div className="image-preview">
          <img src={imagePreviewUrl} alt="Uploaded preview" />
        </div>
      )}

      <div style={{ marginTop: "0.75rem", textAlign: "right" }}>
        <button onClick={onSubmit} disabled={disabled || !imageFile}>
          Extract & Convert
        </button>
      </div>
    </div>
  );
}
