"use client";

import { useMemo, useState } from "react";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000";

type JsonValue = Record<string, unknown> | unknown[] | null;

export default function HomePage() {
  const [link, setLink] = useState("");
  const [imageFile, setImageFile] = useState<File | null>(null);
  const [videoFile, setVideoFile] = useState<File | null>(null);
  const [batchItems, setBatchItems] = useState("");
  const [jobId, setJobId] = useState("");
  const [jsonResult, setJsonResult] = useState<JsonValue>(null);
  const [loading, setLoading] = useState(false);

  const prettyJson = useMemo(() => JSON.stringify(jsonResult, null, 2), [jsonResult]);

  async function submitLink() {
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/api/ingest/link`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ reddit_url: link }),
      });
      setJsonResult(await res.json());
    } finally {
      setLoading(false);
    }
  }

  async function submitImage() {
    if (!imageFile) return;
    setLoading(true);
    try {
      const form = new FormData();
      form.append("file", imageFile);
      const res = await fetch(`${API_BASE}/api/ingest/image`, { method: "POST", body: form });
      setJsonResult(await res.json());
    } finally {
      setLoading(false);
    }
  }

  async function submitVideo() {
    if (!videoFile) return;
    setLoading(true);
    try {
      const form = new FormData();
      form.append("file", videoFile);
      const res = await fetch(`${API_BASE}/api/ingest/video`, { method: "POST", body: form });
      setJsonResult(await res.json());
    } finally {
      setLoading(false);
    }
  }

  async function submitBatch() {
    setLoading(true);
    try {
      const items = batchItems
        .split("\n")
        .map((x) => x.trim())
        .filter(Boolean)
        .map((value) => {
          if (value.includes("/comments/")) return { type: "link", value };
          if (value.match(/\.(mp4|mov|mkv|avi)(\?|$)/i)) return { type: "video", value };
          return { type: "image", value };
        });
      const res = await fetch(`${API_BASE}/api/ingest/batch`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ items, async_mode: true }),
      });
      const payload = await res.json();
      setJsonResult(payload);
      if (payload.job_id) setJobId(payload.job_id);
    } finally {
      setLoading(false);
    }
  }

  async function pollJob() {
    if (!jobId) return;
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/api/jobs/${jobId}`);
      setJsonResult(await res.json());
    } finally {
      setLoading(false);
    }
  }

  function downloadJson() {
    if (!jsonResult) return;
    const blob = new Blob([JSON.stringify(jsonResult, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "ingestion-output.json";
    a.click();
    URL.revokeObjectURL(url);
  }

  return (
    <main style={{ padding: 20, display: "grid", gridTemplateColumns: "1fr 1fr", gap: 20 }}>
      <section>
        <h2>Multi-Input Ingestion</h2>
        <div>
          <h3>Reddit Link</h3>
          <input
            style={{ width: "100%" }}
            value={link}
            onChange={(e) => setLink(e.target.value)}
            placeholder="https://www.reddit.com/r/.../comments/..."
          />
          <button disabled={loading || !link} onClick={submitLink}>
            Submit Link
          </button>
        </div>

        <div>
          <h3>Image Upload</h3>
          <input type="file" accept="image/*" onChange={(e) => setImageFile(e.target.files?.[0] || null)} />
          <button disabled={loading || !imageFile} onClick={submitImage}>
            Submit Image
          </button>
        </div>

        <div>
          <h3>Video Upload</h3>
          <input type="file" accept="video/*" onChange={(e) => setVideoFile(e.target.files?.[0] || null)} />
          <button disabled={loading || !videoFile} onClick={submitVideo}>
            Submit Video
          </button>
        </div>

        <div>
          <h3>Batch (one URL per line)</h3>
          <textarea
            style={{ width: "100%", minHeight: 120 }}
            value={batchItems}
            onChange={(e) => setBatchItems(e.target.value)}
            placeholder="https://www.reddit.com/...&#10;https://example.com/img.jpg&#10;https://example.com/video.mp4"
          />
          <button disabled={loading || !batchItems.trim()} onClick={submitBatch}>
            Submit Batch
          </button>
        </div>

        <div>
          <h3>Job Status</h3>
          <input value={jobId} onChange={(e) => setJobId(e.target.value)} placeholder="job_id" />
          <button disabled={loading || !jobId} onClick={pollJob}>
            Check Job
          </button>
        </div>
      </section>

      <section>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <h2>JSON Preview</h2>
          <button onClick={downloadJson} disabled={!jsonResult}>
            Download JSON
          </button>
        </div>
        <pre
          style={{
            background: "#111",
            color: "#0f0",
            padding: 12,
            minHeight: 500,
            overflow: "auto",
          }}
        >
          {prettyJson || "{}"}
        </pre>
      </section>
    </main>
  );
}

