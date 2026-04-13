import { useRef, useEffect } from "react";

export default function AudioPlayer({ blobUrl, autoPlay }) {
  const audioRef = useRef(null);

  useEffect(() => {
    if (blobUrl && autoPlay && audioRef.current) {
      audioRef.current.play().catch(() => {});
    }
  }, [blobUrl, autoPlay]);

  if (!blobUrl) return null;

  return (
    <div className="panel audio-player">
      <audio ref={audioRef} src={blobUrl} controls />
      <a
        className="download-btn"
        href={blobUrl}
        download="speech.mp3"
      >
        Download MP3
      </a>
    </div>
  );
}
