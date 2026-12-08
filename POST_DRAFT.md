# X Post Drafts and Publishing Checklist

Publish one of the drafts below from a public (unprotected) X account before `2026-12-09T01:10:00Z`, attaching either `media/launch-poster.png` (recommended crisp 16:9 visual) or `media/launch-clip.mp4` (8-second 720p H.264/AAC launch clip) directly to the post.

## Primary Draft (251 characters)

```text
Most launches die in silence or fake it with bots. This one locked real USDC in open escrow and let the timeline judge: likes + reposts + quotes win.

Quote this with what you shipped this week so builders find it.

#LaunchPost makefun-marina-kite-hay
```

## Alternate Draft A (239 characters)

```text
Zero paid reach, zero engagement pods. A launch bounty backed by on-chain USDC where real timeline signal (likes, reposts, quotes) decides the top 3.

Drop what you are launching in the quotes so people actually see it.

#LaunchPost makefun-marina-kite-hay
```

## Alternate Draft B (224 characters)

```text
The honest way to run a launch on X: open escrow, public rules, and real builders amplifying each other instead of buying fake likes.

Quote this with your current build.

#LaunchPost makefun-marina-kite-hay
```

## Pre-Publish Checklist

1. Confirm your X account is public (posts are not protected) and stays public until results are published.
2. Attach `media/launch-poster.png` or `media/launch-clip.mp4` directly to the post (not via a link preview).
3. Verify the post's own text contains both `#LaunchPost` (whole word) and your play code `makefun-marina-kite-hay`.
4. Publish before `2026-12-09T01:10:00Z`.
5. Copy the post link (`https://x.com/<handle>/status/<id>`) and replace the placeholder URL in `POST.json`.
6. Run `MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts` to verify `out/POST.json` matches `POST.json` byte for byte.
