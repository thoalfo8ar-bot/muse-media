# SERIES — مريم وأروى: أسرار عالم الجمال (MUSE cartoon)

Season 1 = 30 episodes. **One episode every 3 days.** Flat full-body cartoon, Iraqi dialect, ~60s vertical.
Every episode is **published as an Instagram Trial Reel** on MUSE (blogId 8406749), autoPublish, via Metricool.

## Bible
- **مريم** = the daughter (young, curious). character.py / char_body.py who='maryam' (plum tee).
- **أروى** = the MOTHER (warm, knowledgeable). who='arwa' (teal tee, bun, earrings).
- Premise: a magic mirror sends them time-travelling through beauty history; each episode = one era/culture and its real beauty secret, tied back to modern care. Dialogue is **Iraqi dialect**, warm and fun, with one useful/true fact per episode and a cliffhanger ending ("نشوفكم بالحلقة الجاية").
- Historical facts MUST be accurate — verify with web search before writing each script.
- Visuals: full-body flat characters (char_body.body), scene backgrounds (scenes_bg + new per era), MUSE logo badge corner, NO on-screen dialogue captions (voices only), title card + end tag only.
- Voices (ElevenLabs, model eleven_v4, generations_count 1), Iraqi: مريم `lyCai1IuK6JS9oyYHRWs` (Zahraa Nazar), أروى `M7ScG7ysSmXKnFTwvrS9` (Nanoosha), صوت غامض/راوي `gQo27HQwIuSkE1ocE9lJ` (ذوالفقار, + reverb).

## Loose arc (continue the story; adjust as needed)
1 setup → time travel (done). 2 مصر القديمة: سر الكحل. 3 كليوباترا: حمام الحليب والعسل + أحمر الأوكر. 4 الإغريق/الرومان: زيت الزيتون والطين. 5 الصين القديمة: بودرة الرز ولون القرطم. 6 الهند: الحنّة والكركم والكحل. 7 العصر الإسلامي الذهبي: العطور وماء الورد. 8 أوروبا عصر النهضة. 9 اليابان: الغايشا. 10 أفريقيا: الزبدة والطين الأحمر... حتى 30، كل حلقة سر جمال حقيقي + ربط بمنتج/عناية حديثة من ميوز.

## Build an episode (fresh session, every 3 days)
0) RESTORE: clone muse-media, copy kit/, pip install (see DAILY.md step 0) + `pip install cairocffi --break-system-packages`.
1) next episode number = read `kit/state/series_next.txt` (ep1 already done → starts at 2).
2) Read this file + the last episode's script note in `kit/state/series_log.md` for continuity.
3) WRITE the next episode script (Iraqi dialect, ~10-12 short lines, mother=أروى/daughter=مريم, one true fact, cliffhanger). **Web-search to confirm the historical facts first.**
4) **LANGUAGE CHECK (mandatory):** reread every line and make sure it's natural **Iraqi** (not Gulf/MSA). Fix anything off.
5) Backgrounds: reuse scenes_bg where it fits; add new era backgrounds in the same flat cairo style.
6) VO: generate each line with the right voice (above). **Download + REVIEW the audio**: transcribe each clip (creative_transcribe_audio) and compare to the script; if a word came out wrong or non-Iraqi, regenerate that line. Only proceed when the spoken words match the Iraqi script.
7) Build the video like ep1.py (full-body figures + motion, timeline driven by VO durations, NO captions, title + end tag), mux VO + music + SFX.
8) PUBLISH as Instagram **Trial Reel** on MUSE: push video+cover to muse-media, raw URL, then Metricool createScheduledPost blogId 8406749, instagramData {type:"TRIAL_REEL", showReelOnFeed:false}, videoThumbnailUrl=cover, Iraqi caption + series hashtags + app link, schedule for a good evening slot (≈21:00 Baghdad).
9) Append a one-line summary to `kit/state/series_log.md`, write next number to `kit/state/series_next.txt`, commit+push. (Recurring schedule handles the next run — do not self-schedule.)
If a step can't complete (e.g. browser/connector down), message the user what's left and stop.
