# Browser Battle

[Watch or download the 32-second film](https://raw.githubusercontent.com/MaTriXy/browser-benchmarks/main/media/browser-battle.mp4) · [Cover](battle.png) · [Live infographic](live.png) · [Crawl infographic](crawl.png)

The panda courier and ruby knight are original interpretations for this independent comparison. The film uses instrumental music and on-screen results. Each round has its own winner.

| Time | Round | Lightpanda | Blood Browser |
|---|---|---:|---:|
| 0:04 | Median time to read live text | **237 ms** | 290 ms |
| 0:10 | Median PSS after load | **53.2 MiB** | 101.6 MiB |
| 0:16 | Pages at or above 90% word F1 against Chromium | 11/15 | **15/15** |
| 0:22 | Median time for 100 shopping sessions | 2.04 s | **1.76 s** |

The first three rounds use the [live measurements](../live/sites.csv). The fourth uses the [InstaBox demo](../cloud/raw.jsonl). Shopping times overlap across the three runs. The 26 December 2026 graphics and film are fixed snapshots. Check the numbers in the renderer before publishing a new edition.

## Render locally

From this directory, run the following with Node.js, npm and FFmpeg. The renderer draws the characters and arena frame by frame. It reuses the embedded soundtrack from the published MP4. The illustrated cover is a separate asset.

```sh
cd source
npm ci
node art.cjs charts
node art.cjs | ffmpeg -f rawvideo -pixel_format rgba -video_size 1600x900 -framerate 30 -i pipe:0 -i ../browser-battle.mp4 -map 0:v -map 1:a -c:v libx264 -preset fast -crf 17 -pix_fmt yuv420p -c:a copy -movflags +faststart remake.mp4
```

Cover illustration generated with OpenAI image generation. Original instrumental score generated with Sound. Typography uses Anton, Barlow and Barlow Condensed via Fontsource.
