# Niche: TERRA UNVEILED

## Channel

- Name: **TERRA UNVEILED**, handle `@TerraUnveiledFilms`. Tagline: THE EARTH HOLDS MORE SECRETS. (name and tagline never change without the owner's OK)
- Niche: cinematic science documentaries about real Earth events and places: impacts, eruptions, megafloods, tsunamis, earthquakes, lost landscapes.
- Audience (Studio data to 10 Dec 2026): 81% aged 55+, 59.5% watch on TV, top country USA; traffic from Browse and Suggested, search ~0.
- Video language: American English. Talk to the user in Indonesian, short.
- Format: long-form 15–20 min, one episode a week. Script 2,300–3,000 words (150 wpm).
- Roadmap: `niche/roadmap.md` = roadmap r3b (owner approved 11 Dec 2026). Next: EP10 Chicxulub, EP11 Tambora 1815, EP12 Vajont 1963, EP13 Mount St. Helens, EP14 Alaska 1964.
- Finished before this repo (local pipeline, `D:/Dokumenter/EXTREME_EARTH_STUDIO`): EP01–EP05, EP09 Lituya Bay (airs 18 Dec 2026). Episode numbers continue at EP10 (`episodes/ep010`).

## Packaging rules (from channel data)

- Every episode: a real dated event or a named place, one hard number, ideally a US place or one famous in the US.
- EP01 (number + place, 8.36% CTR) beat EP02 (no number, 3.59%). Title < 60 chars with the number/place; thumbnail text that does not repeat the title.
- The thumbnail promise appears on screen in the first 10 s (EP01 lost ~10% of viewers at 0:09–0:18).
- Viewers watch on TV: big, high-contrast text; music and ambience low under the voice (EP01 comment: background too loud).
- Stand-in footage of another place breaks trust (EP01 comments: Hawaii, Oregon). Prefer real footage of the place; tag any stand-in honestly.

## Visual mix

- Moving real footage at least 50%, 2D/2.5D Remotion 30–35%, archive stills at most 15% (move, ≤ 6 s, never two in a row).
- Maps: public-domain basemaps (USGS in the US, Natural Earth elsewhere). Real terrain where it helps.
- Blender only on request.

## Voice and script

- Voiceover: Chatterbox on Colab A (T4), cloned from the owner's reference `voice/voice_reference.wav` (owner's own voice; disclose on upload).
- Voice profile: `niche/voice.md`.
- Hook rule: the first sentence states the mystery with the number and place; every answer opens the next question.
- Structure: cold open, ident, place, history, the event, the evidence, A/B/C climax, latest update, last line restates the core rule. Two real silences. One short history section and one "latest update" section from recent sources.

## Series look (identical in every episode)

Base: Obsidian #101720, Deep Slate #243746.   Accent 1: Ancient Gold #D6A65D (the thing being revealed, one per frame).   Accent 2: living water #2E8CA3 (diagrams only).
Text: Bone White #E7E5DF; notes and sources Stone Grey #A5ADB6.
Finish: light vignette, no heavy grain.
Callouts: dot + thin line + Inter SemiBold title + Inter Regular sub-line; honest footer (illustrative / not to scale / source).
Type: Cinzel SemiBold headlines (SIL OFL), Inter for everything else.   Motion: slow eased reveals, "the veil lifts" gold edge wipe.
Remotion palette: `remotion/src/theme.ts`

## Sources

Facts (primary): USGS Publications Warehouse, NPS, NOAA, NASA, peer-reviewed papers with DOI, national geological surveys. Wikipedia only to find them.
Footage allowed: public domain (USGS, NPS, NOAA, NASA, NARA, Prelinger), CC0, CC BY with attribution, Pexels License (searched from the owner's laptop browser; direct videos.pexels.com links logged in sources.md).
Footage not allowed: CC BY-SA, FAL, GFDL (owner rule for this channel), TV news, other YouTubers' videos, film or documentary footage. Pixabay only if the owner allows it (not on this channel's licence list since 8 Dec 2026).
Music: Kevin MacLeod (CC BY 4.0) or CC0, low under the voice.

## Channel description

```
The Earth is far stranger, older, and more extraordinary than we imagine.
Welcome to Terra Unveiled — a journey into the hidden worlds, extraordinary landscapes, geological mysteries, and forgotten forces that have shaped our planet.
Through cinematic footage, scientific discoveries, immersive storytelling, and original visual reconstructions, we explore not just what happened, but why.
Subscribe to Terra Unveiled and explore the extraordinary story of our planet.
The Earth Holds More Secrets.
```

## Subscribe banner (from EP010, owner 2026-12-13)

Every episode: one `[CTA]` tag in script.md on a footage beat of at least 6 s right after the biggest payoff (about two thirds in). rough_cut.py lays `tools/assets/subscribe_cta.webm` (5 s, transparent, TERRA UNVEILED + @TerraUnveiledFilms, SUBSCRIBE click then bell) over it with two mouse clicks. Re-render the asset with `cd remotion && npx remotion render src/index.ts subscribe-cta ../tools/assets/subscribe_cta.webm --codec=vp8 --image-format=png --pixel-format=yuva420p`. Never a fake subscriber count.
