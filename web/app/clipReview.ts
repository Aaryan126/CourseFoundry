export type ClipReviewTopic = {
  review_status: string;
};

export type ClipReviewClip = {
  status: string;
};

export function isTopicReadyForClipGeneration(topic: ClipReviewTopic): boolean {
  return topic.review_status === "accepted" || topic.review_status === "edited";
}

export function clipSpotCheckActionsDisabled(clip: ClipReviewClip): boolean {
  return clip.status === "superseded";
}
