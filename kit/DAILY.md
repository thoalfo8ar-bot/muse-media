# DAILY RUN — MUSE + Elham (rebuilt 2026-12-28)

> LAYOUT: keep key content (logo, headline, CTA, app link, QR, price) OUT of platform dead zones — corners, and the top/bottom/right UI bands on IG/FB stories & reels. Follow `kit/SAFE_ZONES.md` and verify it when eyeballing every build.

> LANGUAGE: all content (captions, voice-overs, card/reel text) must be in **Iraqi dialect**, never Gulf dialect. MUSE = feminine tone; Elham = shop-owner/wholesale tone. Messages to the user: masculine Iraqi, short, with lists.

## 0. RESTORE FIRST (every run — container may have reset)
```bash
cd /home/claude && rm -rf muse-media && \
git clone -q https://github.com/thoalfo8ar-bot/muse-media.git && \
mkdir -p /home/claude/kit && cp -r muse-media/kit/* /home/claude/kit/ && \
pip install -q --break-system-packages Pillow numpy scipy qrcode rembg onnxruntime arabic-reshaper python-bidi
```
(arabic-reshaper + python-bidi are required by muse.py — without them every build crashes.)
If `/home/claude/kit/muse.py` missing after this, STOP and tell the user the GitHub backup is gone.
Logs/state live in `kit/state/` in the repo: used_muse.txt, used_elham.txt, ideas_used.txt, notif_plan.json.

## Brands
| | MUSE | Elham / Art Inspiration |
|---|---|---|
| kit | `muse` | `elham` |
| Metricool blogId | 8406749 | 8554183 |
| Awtad storefront | 7 | 2 |
| IG | @muse.careyou | @art_inspiration.iq |
| FB page | 122105251245557672 | (page connected in Metricool) |
| colour | plum (107,43,71) | blue (0,0,255) |
| caption | feminine, prices in IQD | wholesale/shop-owner, NO prices |
| app | musestore.beauty/app | art-inspiration.com/app |

## 1. Products (via built-in browser — shell is blocked for musestore.beauty)
User is logged into Awtad (app.awtad-erp.com). For each brand pull ~8 in-stock products with image + name + brand + price (MUSE only) from the storefront admin (MUSE storefront 7, Elham storefront 2). Save images to `kit/img/`. Avoid IDs in `state/used_*.txt` (last 14 days). Run `cutcheck.py` on every cut.

## 2. Content — 4 posts + 1 reel per brand per day
- Posts: mix of tip / routine / question / product. New idea not repeated vs `state/ideas_used.txt` (14d).
  - tip/routine/question → `python3 cards.py spec.json out/<dir>`  (makes post.jpg + story.jpg). For **routine** cards keep `title` to ONE line — a 2-line title pushes the step names/prices down and they collide with the footer link + QR. Always eyeball each built post.jpg.
  - product → `python3 muse.py single spec.json out/<dir>`  (post.jpg)
- Before building reels, read `kit/REEL_LESSONS.md` and apply its techniques (hook caption, one-word cards, fast cuts, 2-layer end CTA).
- Reel (kit-aware, both brands): `python3 reel.py reel.json out/<brand>/reel.mp4` (hook + 3 products + end; elham=blue, muse=plum). muse_lux.py is the old MUSE-only version kept for reference.
  - Voice-over: generate with ElevenLabs, download the mp3, then mix under the reel: `ffmpeg -i reel.mp4 -i vo.mp3 -filter_complex "[0:a]volume=0.22[m];[1:a]volume=1.1[v];[m][v]amix=inputs=2:duration=first[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k reel_vo.mp4`
  - MUSE reel: append outro AFTER mixing VO → `python3 add_outro.py out/muse/reel_vo.mp4 out/muse/reel_final.mp4`
- Products: Elham via `python3 fetch_elham.py N seed out.json` (shell). MUSE via `python3 fetch_muse.py N seed out.json` (shell — musestore.beauty/llms-full.txt + product images are shell-reachable as of 2026-12-29; this replaces the muse_pick.js browser dance, kept only as fallback). Fetch a deep pool (N≈18) and run `cutcheck.py` on every image — several products are shade swatches / have white halos; use only clean cuts for product posts, routine cards and reels. NOTE: elevenlabsusercontent.com and api.awtad-erp.com are shell-reachable too.
- Voiced reel VO: ElevenLabs MCP, voice ذوالفقار `gQo27HQwIuSkE1ocE9lJ`, model `eleven_v4`, generations_count 1. Write گ/چ directly. Download via built-in browser (see AUDIO note). Lay VO under the reel; also post reels to TikTok.
- Stories: +15 min after the posts.

## 3. Schedule on Metricool (createScheduledPost)
Top-level: date (ISO +03:00), blogId. info{}: autoPublish, draft:false, providers[{network}], publicationDate{dateTime,timezone:Asia/Baghdad}, instagramData{type POST|STORY|REEL,showReelOnFeed}, facebookData{type}, tiktokData{privacyOption:PUBLIC_TO_EVERYONE,title,commercialContentOwnBrand:true}, media[rawGitHubURL], videoThumbnailUrl, text. Push media to muse-media repo first; build raw URL `https://raw.githubusercontent.com/thoalfo8ar-bot/muse-media/<SHA>/<dir>/<file>`; curl-verify 200.

## 4. Awtad push notifications (4/day, built-in browser)
| time (Baghdad) | brand | type |
|---|---|---|
| 11:00 | Elham | brand |
| 13:00 | MUSE | brand |
| 16:00 | Elham | marketing |
| 19:00 | MUSE | marketing |
Flow: preview_start storefrontsstorefronts/<7 or 2>/content → الإشعارات tab → check «الإشعارات المرسلة» (skip if sent today / >2h late) → **COMPOSE + LANGUAGE CHECK (MANDATORY, before typing): write العنوان + نص الإشعار, then re-read both and verify the wording is correct, natural IRAQI dialect (not Gulf, not stiff MSA), with no typos/spelling errors and the brand name right. A previous MUSE push went out with an error — fix the text BEFORE entering it.** → form_input العنوان + نص الإشعار → click «ماركة» → set brand via the HIDDEN NATIVE `<select>` (read_page → find combobox ref with ACM/BIODERMA… options → form_input exact brand name) → **re-read the filled fields on screen one last time (confirm Iraqi + no typo) BEFORE clicking send** → «إرسال الإشعار» → verify «في الانتظار».

## 5. AUDIO (ElevenLabs download via built-in browser)
elevenlabsusercontent.com + storage.googleapis.com are egress-blocked in shell. javascript_tool needs `action:"javascript_exec"` + code in `text` param. preview_start elevenlabsusercontent.com/robots.txt → js fetch(EXACT download_url, full response-content-disposition verbatim)→arrayBuffer→btoa on window.__B64 → 2nd js returns window.__B64 (auto-saves to /tmp/claude-tool-results/*.txt) → workspace: json.load, raw_decode the text, base64.b64decode → mp3.

## 6. Close out
Update `state/used_muse.txt`, `state/used_elham.txt`, `state/ideas_used.txt`. Commit+push repo (kit + media). Schedule tomorrow's 08:30 Baghdad run (one-shot trigger that re-schedules the next day at the end).
