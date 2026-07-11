"use client";

import { FormEvent, useState } from "react";

type Job = {
  id: string;
  video_id: string | null;
  course_id: string | null;
  source_kind: string;
  source_uri: string;
  status: "queued" | "processing" | "complete" | "failed";
  progress: number;
  error_message: string | null;
};

type Transcript = {
  text: string;
  words: Array<{
    text: string;
    start_seconds: number;
    end_seconds: number;
  }>;
};

const pipelineBaseUrl =
  process.env.NEXT_PUBLIC_PIPELINE_BASE_URL ?? "http://localhost:8000";

export default function HomePage() {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [url, setUrl] = useState("");
  const [job, setJob] = useState<Job | null>(null);
  const [transcript, setTranscript] = useState<Transcript | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function uploadFile(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!selectedFile) {
      setMessage("Choose a video or audio file first.");
      return;
    }
    setIsSubmitting(true);
    setMessage(null);
    setTranscript(null);
    const formData = new FormData();
    formData.append("file", selectedFile);
    await createJob(`${pipelineBaseUrl}/videos/upload`, {
      method: "POST",
      body: formData,
    });
  }

  async function submitUrl(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setIsSubmitting(true);
    setMessage(null);
    setTranscript(null);
    await createJob(`${pipelineBaseUrl}/videos/url`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url }),
    });
  }

  async function createJob(endpoint: string, init: RequestInit) {
    try {
      const response = await fetch(endpoint, init);
      if (!response.ok) {
        const body = await response.json().catch(() => null);
        throw new Error(body?.detail ?? `Request failed with ${response.status}`);
      }
      setJob((await response.json()) as Job);
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Request failed.");
    } finally {
      setIsSubmitting(false);
    }
  }

  async function refreshJob() {
    if (!job) return;
    setMessage(null);
    const response = await fetch(`${pipelineBaseUrl}/videos/jobs/${job.id}`);
    if (!response.ok) {
      setMessage(`Job refresh failed with ${response.status}.`);
      return;
    }
    const nextJob = (await response.json()) as Job;
    setJob(nextJob);
    if (nextJob.status === "complete" && nextJob.video_id) {
      const transcriptResponse = await fetch(
        `${pipelineBaseUrl}/videos/${nextJob.video_id}/transcript`,
      );
      if (transcriptResponse.ok) {
        setTranscript((await transcriptResponse.json()) as Transcript);
      }
    }
  }

  return (
    <main className="shell">
      <section className="panel">
        <h1>CourseFoundry</h1>
        <p>Upload or link a lecture to start Phase 1 ingestion.</p>

        <div className="forms">
          <form onSubmit={uploadFile}>
            <label htmlFor="video-file">Video or audio file</label>
            <input
              id="video-file"
              type="file"
              accept="audio/*,video/*"
              onChange={(event) => setSelectedFile(event.target.files?.[0] ?? null)}
            />
            <button disabled={isSubmitting} type="submit">
              Upload
            </button>
          </form>

          <form onSubmit={submitUrl}>
            <label htmlFor="video-url">Direct audio/video URL</label>
            <input
              id="video-url"
              type="url"
              value={url}
              onChange={(event) => setUrl(event.target.value)}
              placeholder="https://example.com/lecture.mp4"
            />
            <button disabled={isSubmitting || !url} type="submit">
              Ingest URL
            </button>
          </form>
        </div>

        {message ? <p className="message">{message}</p> : null}
      </section>

      {job ? (
        <section className="panel">
          <div className="jobHeader">
            <h2>Ingestion Status</h2>
            <button type="button" onClick={refreshJob}>
              Refresh
            </button>
          </div>
          <dl>
            <div>
              <dt>Job</dt>
              <dd>{job.id}</dd>
            </div>
            <div>
              <dt>Status</dt>
              <dd>{job.status}</dd>
            </div>
            <div>
              <dt>Progress</dt>
              <dd>{job.progress}%</dd>
            </div>
            {job.error_message ? (
              <div>
                <dt>Error</dt>
                <dd>{job.error_message}</dd>
              </div>
            ) : null}
          </dl>
        </section>
      ) : null}

      {transcript ? (
        <section className="panel">
          <h2>Transcript</h2>
          <p>{transcript.text}</p>
          <p>{transcript.words.length} timestamped words stored.</p>
        </section>
      ) : null}
    </main>
  );
}
