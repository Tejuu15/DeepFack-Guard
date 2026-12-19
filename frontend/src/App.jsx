import { useMemo, useState } from "react";
import { Activity, AlertTriangle, ArrowUpRight, CheckCircle2, FileImage, Fingerprint, ScanFace, Shield, ShieldCheck, UploadCloud, X } from "lucide-react";

const API_BASE = (import.meta.env.VITE_API_URL || "").replace(/\/$/, "");
const formatPercent = (value) => `${(Number(value) * 100).toFixed(2)}%`;

export default function App() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState("");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const fileSize = useMemo(() => file ? `${(file.size / 1024 / 1024).toFixed(2)} MB` : "", [file]);

  function chooseFile(nextFile) {
    setError("");
    setResult(null);
    if (!nextFile) return;
    if (!["image/jpeg", "image/png", "image/webp"].includes(nextFile.type)) {
      setError("Choose a JPG, PNG, or WEBP image.");
      return;
    }
    if (nextFile.size > 10 * 1024 * 1024) {
      setError("Maximum image size is 10 MB.");
      return;
    }
    if (preview) URL.revokeObjectURL(preview);
    setFile(nextFile);
    setPreview(URL.createObjectURL(nextFile));
  }

  async function analyze() {
    if (!file) return;
    if (!API_BASE) {
      setError("Prediction API is not configured. Set VITE_API_URL in Vercel.");
      return;
    }
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const form = new FormData();
      form.append("file", file);
      const response = await fetch(`${API_BASE}/predict`, { method: "POST", body: form });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Prediction request failed.");
      setResult(data);
    } catch (e) {
      setError(e.message || "Unable to reach the prediction service.");
    } finally {
      setLoading(false);
    }
  }

  function reset() {
    if (preview) URL.revokeObjectURL(preview);
    setFile(null);
    setPreview("");
    setResult(null);
    setError("");
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <a className="brand" href="#"><span className="brand-mark"><ShieldCheck size={21}/></span>deepguard<span className="brand-dot">.</span></a>
        <div className="top-status"><span className="live-dot"/> AI IMAGE AUTHENTICITY</div>
        <a className="github-link" href="https://github.com/Tejuu15/DeepFack-Guard" target="_blank" rel="noreferrer">Source code <ArrowUpRight size={15}/></a>
      </header>

      <main>
        <section className="hero">
          <div className="eyebrow"><span/> DIGITAL MEDIA FORENSICS <span className="eyebrow-line"/></div>
          <h1>See beyond the <em>image.</em></h1>
          <p className="hero-copy">Analyze facial imagery with an EfficientNet-B0 deep learning model. Upload an image to inspect its authenticity score.</p>
          <div className="hero-tags"><span><ScanFace size={15}/> EfficientNet-B0</span><span><Fingerprint size={15}/> Neural analysis</span><span><Activity size={15}/> Model inference</span></div>
        </section>

        <section className="workspace">
          <div className="panel upload-panel">
            <div className="panel-heading"><div><span className="step">01</span><h2>Image input</h2></div><span className="subtle-label">UPLOAD MEDIA</span></div>
            {!file ? (
              <label className="dropzone" htmlFor="image-input" onDragOver={e => e.preventDefault()} onDrop={e => { e.preventDefault(); chooseFile(e.dataTransfer.files?.[0]); }}>
                <input id="image-input" type="file" accept="image/jpeg,image/png,image/webp" onChange={e => chooseFile(e.target.files?.[0])}/>
                <span className="upload-icon"><UploadCloud size={27}/></span>
                <strong>Drop an image here</strong>
                <span className="drop-copy">or <span className="browse">browse files</span> from your device</span>
                <span className="file-hint">JPG, PNG or WEBP · MAX 10 MB</span>
              </label>
            ) : (
              <div className="preview-wrap">
                <div className="preview-image"><img src={preview} alt="Selected upload"/></div>
                <div className="file-row"><span className="file-icon"><FileImage size={18}/></span><div className="file-meta"><strong>{file.name}</strong><small>{fileSize}</small></div><button className="icon-button" onClick={reset} aria-label="Remove image"><X size={17}/></button></div>
              </div>
            )}
            {error && <div className="error-note"><AlertTriangle size={17}/>{error}</div>}
            <button className="analyze-button" disabled={!file || loading} onClick={analyze}>
              {loading ? <><span className="spinner"/> ANALYZING IMAGE</> : <><ScanFace size={18}/> ANALYZE IMAGE <ArrowUpRight size={16}/></>}
            </button>
            <p className="privacy-note"><Shield size={14}/> Image is sent to the prediction API for analysis.</p>
          </div>

          <div className="panel result-panel">
            <div className="panel-heading"><div><span className="step">02</span><h2>Analysis result</h2></div><span className="subtle-label">MODEL OUTPUT</span></div>
            {!result ? (
              <div className="empty-state"><div className="scan-art"><div className="scan-ring ring-one"/><div className="scan-ring ring-two"/><ScanFace size={45}/><span className="scan-cross cross-a"/><span className="scan-cross cross-b"/></div><strong>Awaiting image analysis</strong><p>Upload an image and run the model to see the classification and confidence breakdown.</p><div className="empty-rule"><span/> READY TO UPLOAD <span/></div></div>
            ) : (
              <div className="result-content">
                <div className={`verdict ${result.result === "REAL" ? "real" : "fake"}`}>
                  {result.result === "REAL" ? <CheckCircle2 size={23}/> : <AlertTriangle size={23}/>}
                  <div><small>CLASSIFICATION</small><strong>{result.result === "REAL" ? "REAL IMAGE" : "POSSIBLE DEEPFAKE"}</strong></div>
                  <span className="verdict-confidence">{formatPercent(result.confidence)}</span>
                </div>
                <div className="prob-title">PROBABILITY BREAKDOWN</div>
                <div className="prob-row"><div><span>REAL</span><strong>{formatPercent(result.real_probability)}</strong></div><div className="track"><span className="real-track" style={{width: formatPercent(result.real_probability)}}/></div></div>
                <div className="prob-row"><div><span>DEEPFAKE</span><strong>{formatPercent(result.fake_probability)}</strong></div><div className="track"><span className="fake-track" style={{width: formatPercent(result.fake_probability)}}/></div></div>
                <div className="threshold-note">Decision threshold <strong>{Number(result.threshold).toFixed(2)}</strong><span>REAL probability ≥ threshold → REAL</span></div>
                <p className="result-disclaimer">Predictions are estimates, not definitive proof of authenticity.</p>
                <button className="reset-button" onClick={reset}>Analyze another image</button>
              </div>
            )}
          </div>
        </section>

        <section className="metrics">
          <div><span>MODEL ARCHITECTURE</span><strong>EfficientNet-B0</strong></div>
          <div><span>TRAINING DATASET</span><strong>100K images</strong></div>
          <div><span>TEST ACCURACY*</span><strong>86.50%</strong></div>
          <div><span>DECISION THRESHOLD</span><strong>0.48</strong></div>
        </section>
        <p className="metrics-footnote">*Reported project test metrics. Performance may vary for images outside the training distribution.</p>
      </main>
      <footer><span>DEEPGUARD · AI-POWERED IMAGE AUTHENTICITY</span><span>Built for responsible media verification</span></footer>
    </div>
  );
}
