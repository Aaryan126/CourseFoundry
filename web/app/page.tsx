"use client";

import { FormEvent, useState } from "react";
import { detectCoverageGaps } from "./topicCoverage";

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

type Topic = {
  id: string;
  course_id: string;
  video_id: string;
  title: string;
  summary: string | null;
  start_seconds: number;
  end_seconds: number;
  review_status: "proposed" | "accepted" | "edited" | "dismissed";
  ai_proposal: Record<string, unknown> | null;
  instructor_revision: Record<string, unknown> | null;
  approved_at: string | null;
  dismissed_at: string | null;
};

const pipelineBaseUrl =
  process.env.NEXT_PUBLIC_PIPELINE_BASE_URL ?? "http://localhost:8000";

export default function HomePage() {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [url, setUrl] = useState("");
  const [job, setJob] = useState<Job | null>(null);
  const [transcript, setTranscript] = useState<Transcript | null>(null);
  const [topics, setTopics] = useState<Topic[]>([]);
  const [topicDrafts, setTopicDrafts] = useState<Record<string, TopicDraft>>({});
  const [manualTopic, setManualTopic] = useState<TopicDraft>({
    title: "",
    summary: "",
    start_seconds: 0,
    end_seconds: 600,
  });
  const [message, setMessage] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isSegmenting, setIsSegmenting] = useState(false);
  const sourceStartSeconds = transcript ? transcriptStartSeconds(transcript) : 0;
  const sourceEndSeconds = transcript ? transcriptEndSeconds(transcript) : 0;
  const coverageGaps =
    transcript && topics.length > 0
      ? detectCoverageGaps(topics, sourceStartSeconds, sourceEndSeconds)
      : [];

  async function uploadFile(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!selectedFile) {
      setMessage("Choose a video or audio file first.");
      return;
    }
    setIsSubmitting(true);
    setMessage(null);
    setTranscript(null);
    setTopics([]);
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
    setTopics([]);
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
        await loadTopics(nextJob.video_id);
      }
    }
  }

  async function loadTopics(videoId: string) {
    const response = await fetch(`${pipelineBaseUrl}/videos/${videoId}/topics`);
    if (!response.ok) {
      setMessage(`Topic refresh failed with ${response.status}.`);
      return;
    }
    const nextTopics = (await response.json()) as Topic[];
    setTopics(nextTopics);
    setTopicDrafts(
      Object.fromEntries(
        nextTopics.map((topic) => [
          topic.id,
          {
            title: topic.title,
            summary: topic.summary ?? "",
            start_seconds: topic.start_seconds,
            end_seconds: topic.end_seconds,
          },
        ]),
      ),
    );
  }

  async function segmentTranscript() {
    if (!job?.video_id) return;
    setIsSegmenting(true);
    setMessage(null);
    try {
      const response = await fetch(`${pipelineBaseUrl}/videos/${job.video_id}/segment`, {
        method: "POST",
      });
      if (!response.ok) {
        const body = await response.json().catch(() => null);
        throw new Error(body?.detail ?? `Segmentation failed with ${response.status}`);
      }
      const nextTopics = (await response.json()) as Topic[];
      setTopics(nextTopics);
      setTopicDrafts(
        Object.fromEntries(
          nextTopics.map((topic) => [
            topic.id,
            {
              title: topic.title,
              summary: topic.summary ?? "",
              start_seconds: topic.start_seconds,
              end_seconds: topic.end_seconds,
            },
          ]),
        ),
      );
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Segmentation failed.");
    } finally {
      setIsSegmenting(false);
    }
  }

  async function updateTopic(topicId: string, draft: TopicDraft) {
    const topic = await topicRequest(`${pipelineBaseUrl}/videos/topics/${topicId}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(draft),
    });
    if (topic) upsertTopic(topic);
  }

  async function acceptTopic(topicId: string) {
    const topic = await topicRequest(`${pipelineBaseUrl}/videos/topics/${topicId}/accept`, {
      method: "POST",
    });
    if (topic) upsertTopic(topic);
  }

  async function dismissTopic(topicId: string) {
    const topic = await topicRequest(`${pipelineBaseUrl}/videos/topics/${topicId}/dismiss`, {
      method: "POST",
    });
    if (topic) {
      setTopics((current) => current.filter((item) => item.id !== topic.id));
    }
  }

  async function mergeTopicWithNext(index: number) {
    const first = topics[index];
    const second = topics[index + 1];
    if (!first || !second) return;
    const topic = await topicRequest(`${pipelineBaseUrl}/videos/topics/merge`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        first_topic_id: first.id,
        second_topic_id: second.id,
      }),
    });
    if (topic && job?.video_id) await loadTopics(job.video_id);
  }

  async function splitTopic(topic: Topic) {
    const splitSeconds = (topic.start_seconds + topic.end_seconds) / 2;
    const response = await fetch(`${pipelineBaseUrl}/videos/topics/${topic.id}/split`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ split_seconds: splitSeconds }),
    });
    if (!response.ok) {
      const body = await response.json().catch(() => null);
      setMessage(body?.detail ?? `Split failed with ${response.status}.`);
      return;
    }
    if (job?.video_id) await loadTopics(job.video_id);
  }

  async function addManualTopic(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!job?.video_id) return;
    const topic = await topicRequest(`${pipelineBaseUrl}/videos/${job.video_id}/topics`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(manualTopic),
    });
    if (topic) {
      upsertTopic(topic);
      setManualTopic({
        title: "",
        summary: "",
        start_seconds: topic.end_seconds,
        end_seconds: topic.end_seconds + 600,
      });
    }
  }

  async function retimeBoundary(index: number, boundary: number) {
    const first = topics[index];
    const second = topics[index + 1];
    if (!first || !second) return;
    const firstDraft = topicDrafts[first.id] ?? topicToDraft(first);
    const secondDraft = topicDrafts[second.id] ?? topicToDraft(second);
    const nextFirst = { ...firstDraft, end_seconds: boundary };
    const nextSecond = { ...secondDraft, start_seconds: boundary };
    setTopicDrafts((current) => ({
      ...current,
      [first.id]: nextFirst,
      [second.id]: nextSecond,
    }));
    await updateTopic(first.id, nextFirst);
    await updateTopic(second.id, nextSecond);
  }

  async function topicRequest(endpoint: string, init: RequestInit) {
    setMessage(null);
    const response = await fetch(endpoint, init);
    if (!response.ok) {
      const body = await response.json().catch(() => null);
      setMessage(body?.detail ?? `Topic request failed with ${response.status}.`);
      return null;
    }
    return (await response.json()) as Topic;
  }

  function upsertTopic(topic: Topic) {
    setTopics((current) =>
      [...current.filter((item) => item.id !== topic.id), topic].sort(
        (first, second) => first.start_seconds - second.start_seconds,
      ),
    );
    setTopicDrafts((current) => ({
      ...current,
      [topic.id]: topicToDraft(topic),
    }));
  }

  return (
    <main className="shell">
      <section className="panel">
        <h1>CourseFoundry</h1>
        <p>Upload or link a lecture, then review the AI-generated outline.</p>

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

      {transcript && job?.video_id ? (
        <section className="panel">
          <div className="jobHeader">
            <h2>Topic Outline</h2>
            <div className="actions">
              <button type="button" onClick={() => loadTopics(job.video_id!)}>
                Refresh
              </button>
              <button disabled={isSegmenting} type="button" onClick={segmentTranscript}>
                {isSegmenting ? "Segmenting" : "Generate Outline"}
              </button>
            </div>
          </div>

          {coverageGaps.length > 0 ? (
            <div className="coverageWarning" role="alert">
              <strong>Unassigned source video ranges</strong>
              <ul>
                {coverageGaps.map((gap) => (
                  <li key={`${gap.start_seconds}-${gap.end_seconds}`}>
                    {formatDuration(gap.duration_seconds)} of source video not currently assigned
                    to any active topic ({formatTime(gap.start_seconds)} -{" "}
                    {formatTime(gap.end_seconds)}).
                  </li>
                ))}
              </ul>
            </div>
          ) : null}

          <div className="topicList">
            {topics.map((topic, index) => {
              const draft = topicDrafts[topic.id] ?? topicToDraft(topic);
              const nextTopic = topics[index + 1];
              return (
                <article className="topicCard" key={topic.id}>
                  <div className="topicHeader">
                    <strong>{formatTime(topic.start_seconds)} - {formatTime(topic.end_seconds)}</strong>
                    <span>{topic.review_status}</span>
                  </div>
                  <label htmlFor={`title-${topic.id}`}>Title</label>
                  <input
                    id={`title-${topic.id}`}
                    value={draft.title}
                    onChange={(event) =>
                      setTopicDrafts((current) => ({
                        ...current,
                        [topic.id]: { ...draft, title: event.target.value },
                      }))
                    }
                  />
                  <label htmlFor={`summary-${topic.id}`}>Summary</label>
                  <textarea
                    id={`summary-${topic.id}`}
                    value={draft.summary}
                    onChange={(event) =>
                      setTopicDrafts((current) => ({
                        ...current,
                        [topic.id]: { ...draft, summary: event.target.value },
                      }))
                    }
                  />
                  <div className="timeGrid">
                    <label>
                      Start
                      <input
                        type="number"
                        min="0"
                        step="1"
                        value={draft.start_seconds}
                        onChange={(event) =>
                          setTopicDrafts((current) => ({
                            ...current,
                            [topic.id]: {
                              ...draft,
                              start_seconds: Number(event.target.value),
                            },
                          }))
                        }
                      />
                    </label>
                    <label>
                      End
                      <input
                        type="number"
                        min="0"
                        step="1"
                        value={draft.end_seconds}
                        onChange={(event) =>
                          setTopicDrafts((current) => ({
                            ...current,
                            [topic.id]: {
                              ...draft,
                              end_seconds: Number(event.target.value),
                            },
                          }))
                        }
                      />
                    </label>
                  </div>
                  {topic.ai_proposal?.evidence ? (
                    <p className="evidence">Why: {String(topic.ai_proposal.evidence)}</p>
                  ) : null}
                  <div className="actions">
                    <button type="button" onClick={() => acceptTopic(topic.id)}>
                      Accept AI suggestion
                    </button>
                    <button type="button" onClick={() => updateTopic(topic.id, draft)}>
                      Edit manually
                    </button>
                    <button type="button" onClick={() => dismissTopic(topic.id)}>
                      Dismiss
                    </button>
                    <button type="button" onClick={() => splitTopic(topic)}>
                      Split
                    </button>
                    <button
                      disabled={!nextTopic}
                      type="button"
                      onClick={() => mergeTopicWithNext(index)}
                    >
                      Merge next
                    </button>
                  </div>
                  {nextTopic ? (
                    <label className="boundary">
                      Boundary
                      <input
                        type="range"
                        min={Math.ceil(topic.start_seconds + 30)}
                        max={Math.floor(nextTopic.end_seconds - 30)}
                        step="1"
                        value={Math.round(draft.end_seconds)}
                        onChange={(event) =>
                          setTopicDrafts((current) => ({
                            ...current,
                            [topic.id]: {
                              ...draft,
                              end_seconds: Number(event.target.value),
                            },
                            [nextTopic.id]: {
                              ...(current[nextTopic.id] ?? topicToDraft(nextTopic)),
                              start_seconds: Number(event.target.value),
                            },
                          }))
                        }
                        onMouseUp={(event) => retimeBoundary(index, Number(event.currentTarget.value))}
                        onTouchEnd={(event) => retimeBoundary(index, Number(event.currentTarget.value))}
                      />
                    </label>
                  ) : null}
                </article>
              );
            })}
          </div>

          <form className="manualTopic" onSubmit={addManualTopic}>
            <h3>Add Topic</h3>
            <input
              aria-label="Manual topic title"
              placeholder="Title"
              value={manualTopic.title}
              onChange={(event) =>
                setManualTopic((current) => ({ ...current, title: event.target.value }))
              }
            />
            <textarea
              aria-label="Manual topic summary"
              placeholder="Summary"
              value={manualTopic.summary}
              onChange={(event) =>
                setManualTopic((current) => ({ ...current, summary: event.target.value }))
              }
            />
            <div className="timeGrid">
              <input
                aria-label="Manual topic start"
                min="0"
                step="1"
                type="number"
                value={manualTopic.start_seconds}
                onChange={(event) =>
                  setManualTopic((current) => ({
                    ...current,
                    start_seconds: Number(event.target.value),
                  }))
                }
              />
              <input
                aria-label="Manual topic end"
                min="0"
                step="1"
                type="number"
                value={manualTopic.end_seconds}
                onChange={(event) =>
                  setManualTopic((current) => ({
                    ...current,
                    end_seconds: Number(event.target.value),
                  }))
                }
              />
            </div>
            <button disabled={!manualTopic.title} type="submit">
              Add
            </button>
          </form>
        </section>
      ) : null}
    </main>
  );
}

type TopicDraft = {
  title: string;
  summary: string;
  start_seconds: number;
  end_seconds: number;
};

function topicToDraft(topic: Topic): TopicDraft {
  return {
    title: topic.title,
    summary: topic.summary ?? "",
    start_seconds: topic.start_seconds,
    end_seconds: topic.end_seconds,
  };
}

function formatTime(seconds: number) {
  const rounded = Math.max(0, Math.round(seconds));
  const minutes = Math.floor(rounded / 60);
  const remainingSeconds = rounded % 60;
  return `${minutes}:${remainingSeconds.toString().padStart(2, "0")}`;
}

function formatDuration(seconds: number) {
  const rounded = Math.max(0, Math.round(seconds));
  const minutes = Math.floor(rounded / 60);
  const remainingSeconds = rounded % 60;
  if (minutes === 0) return `${remainingSeconds}s`;
  return `${minutes}:${remainingSeconds.toString().padStart(2, "0")}`;
}

function transcriptStartSeconds(transcript: Transcript) {
  return transcript.words[0]?.start_seconds ?? 0;
}

function transcriptEndSeconds(transcript: Transcript) {
  return transcript.words.at(-1)?.end_seconds ?? 0;
}
