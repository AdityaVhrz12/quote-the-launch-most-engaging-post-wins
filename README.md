# Quote the Launch: Most Engaging Post Wins

[![make.fun · u-anhtan7d123-quote-the-launch-most-engaging-post-wins-fd396f21](https://make.fun/badge/u-anhtan7d123-quote-the-launch-most-engaging-post-wins-fd396f21.svg)](https://make.fun/bounty/u-anhtan7d123-quote-the-launch-most-engaging-post-wins-fd396f21?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-quote-the-launch-most-engaging-post-wins-fd396f21)
[![rank](https://make.fun/badge/u-anhtan7d123-quote-the-launch-most-engaging-post-wins-fd396f21/AdityaVhrz12/quote-the-launch-most-engaging-post-wins/rank.svg)](https://make.fun/bounty/u-anhtan7d123-quote-the-launch-most-engaging-post-wins-fd396f21/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-quote-the-launch-most-engaging-post-wins-fd396f21)
[![reward](https://make.fun/badge/u-anhtan7d123-quote-the-launch-most-engaging-post-wins-fd396f21/AdityaVhrz12/quote-the-launch-most-engaging-post-wins/reward.svg)](https://make.fun/bounty/u-anhtan7d123-quote-the-launch-most-engaging-post-wins-fd396f21?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-quote-the-launch-most-engaging-post-wins-fd396f21)

# Quote the Launch: Editorial Dispatch Entry

Entry repository for the make.fun bounty **Quote the Launch: Most Engaging Post Wins** (`u-anhtan7d123-quote-the-launch-most-engaging-post-wins-fd396f21`).

## What This Repository Does

- `main.ts` (Node 22, standard library only) reads `POST.json` from the repository root (`MAKEFUN_BOT_DIR` or `/bot`), verifies it is a JSON object with a non-empty string `url`, and copies the exact bytes deterministically to `/output/POST.json` (`MAKEFUN_OUTPUT_DIR` or `/output`) with world-readable permissions (`0644`).
- `scripts/render_media.py` renders the custom launch media from scratch using Python Pillow and `ffmpeg`:
  - `media/launch-poster.png`: 1600x900 (16:9) editorial broadsheet still designed to stand out on X timelines.
  - `media/launch-clip.mp4`: 8-second 1280x720 H.264/AAC animated launch dispatch with synthesized warm chord audio.
- `POST_DRAFT.md` holds the ready-to-publish X post text (carrying `#LaunchPost` and play code `makefun-marina-kite-hay`) plus a short publishing checklist.
- `POST.json` holds the X status URL that the grader reads.

## How to Run Locally

Run the entrypoint the same way the grader invokes it:

```bash
mkdir -p out
MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts
cmp POST.json out/POST.json && echo "Byte-identical output verified"
```

Re-render both media assets at any time:

```bash
python3 scripts/render_media.py
```

## Before Final Submission

Because publishing to X requires a live public X account:

1. Publish the post text from `POST_DRAFT.md` on a public (unprotected) X account with `media/launch-poster.png` or `media/launch-clip.mp4` attached directly to the post.
2. Confirm the post text includes both `#LaunchPost` and `makefun-marina-kite-hay`.
3. Replace the placeholder URL in `POST.json` with the published post URL (`https://x.com/<handle>/status/<id>`).
4. Re-run `MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts` and verify `out/POST.json`.
