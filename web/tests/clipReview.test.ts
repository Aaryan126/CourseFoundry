import { describe, expect, it } from "vitest";
import { clipSpotCheckActionsDisabled, isTopicReadyForClipGeneration } from "../app/clipReview";

describe("clipReview", () => {
  it("allows clip generation only for reviewed topics", () => {
    expect(isTopicReadyForClipGeneration({ review_status: "accepted" })).toBe(true);
    expect(isTopicReadyForClipGeneration({ review_status: "edited" })).toBe(true);
    expect(isTopicReadyForClipGeneration({ review_status: "proposed" })).toBe(false);
    expect(isTopicReadyForClipGeneration({ review_status: "dismissed" })).toBe(false);
  });

  it("prevents additional spot-check actions on superseded clips", () => {
    expect(clipSpotCheckActionsDisabled({ status: "active" })).toBe(false);
    expect(clipSpotCheckActionsDisabled({ status: "flagged" })).toBe(false);
    expect(clipSpotCheckActionsDisabled({ status: "superseded" })).toBe(true);
  });
});
