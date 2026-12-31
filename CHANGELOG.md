## 2026-12-31 -- skill reference fixes
- Fixed skill descriptions that showed a skill ID or raw code instead of a skill name: One Noodle Refill, Coming Right Up♪, Innocent Prayer: Holy Light, Awakened Saint and Heaven's Grace.
- Five descriptions now say "Runaway", matching our name for that skill, instead of "Great Escape".

## 2026-12-31 -- JP New Year update: Maurice
- Added Maurice: her character story, training story, home-screen scenes, 182 voice lines and a voice guide entry. She calls you Tore-san.
- Translated 123 new story and home scenes in total, including new support card stories for Verxina, Win Variation and Maurice, and the New Year event story.
- Translated 562 new text strings (skills, outfits, support cards, missions, titles and gacha banners) and 299 new voice lines.
- Updated the League of Heroes tutorial for the new Welcome League, corrected a skill that named the wrong strategy, and fixed the "Enf of Year" typo in login bonuses.
- Restored eight scenes to official Global wording after automatic UmaTL syncs had replaced them. On the main, full and full-slim branches, syncs can no longer overwrite Global-adopted scenes or song lyrics.
- Fixed 80 lines where Aston Machan's full name had turned into "Aston Ma-chan".

## 2026-12-22 -- JP 2026-12 update
- Added 81 new Japanese text strings (missions, login bonuses, anime/radio notices, compensation items and skill descriptions) and refreshed 6 changed entries including Daring Tact's "Regalia of White Light" racewear and four skill descriptions.
- Translated 3 new home timelines for Dream Journey, Victoire Pisa and Efforia.

## 2026-12-22 -- batch translation model update
- Switched the batch translation and voice-bible scripts from `antigravity/gemini-4-hydrogen-low` to OmniRoute's `task-cheap` ("Task Combo - Cheap") combo, keeping low effort.

## 2026-12-02 -- Global update import
- Adopted official Global wording for 384 interface strings (mostly story titles and missions) and 383 voice lines (mostly Nice Nature and Matikanefukukitaru's new lines), and renamed "Recollection Bookmark" to Global's "Memory Marker".
- Refreshed 1,185 story and home scenes with Global's latest English text, while keeping each character's own nickname for you (Tore-san, Tore-pi and friends), our player choices and our name spellings.
- Kept our wording where Global flattens a character's trainer nickname, plus the calibrated Christmas event tutorial layout and the skill descriptions.

## 2026-12-01 -- dynamic resizing for tutorial boxes
- Resized overflowing tutorial guide popups (`cat63`, 267 entries) using per-entry `$(scale NN)` prefixes calibrated to each popup's box dimensions (`52 cols x 4.9 lines` for standard popups, `58 x 6.0` for wide overlays), replacing an earlier `$(afit)` test whose prefab rect extended past the visible card.
- Unwrapped mid-sentence line breaks on the Christmas Story Event tutorial (`63/61` at 72% with `---` cleaned to `...`, and `63/63` at 88%) so both pages fit clearly above the pagination dots, while keeping the remaining 128 already-fitting entries untouched.
- Updated Global/UmaTL sync protection so future updates preserve `$(scale ...)` and other Hachimi display tags intact.

## 2026-11-30 -- JP and Global update, sync repair
- New JP stories: Air Messiah and Air Shakur's Christmas event (8 scenes), new Air Messiah and Durandal training scenes, Believe's scenes, and three new support card stories for Believe, Dantsu Flame and Air Shakur.
- Translated 338 new strings (new outfits for Air Messiah and Durandal, 19 new skills, support cards, missions and titles) and 123 new voice lines.
- Adopted the latest official Global wording for 65 strings and 428 voice lines, keeping our trainer nicknames and screen-fit sizes.
- The automatic UmaTL sync on Nov 23 had overwritten about 26,000 official Global strings on the main branch. Those are back, along with 100 lost text-size fixes, and the sync can no longer overwrite existing curated lines. Useful UmaTL improvements (about 670 strings and 125 UI labels, including several Festa screens) were kept.
- Win Marilyn now has a voice entry and calls you Tore-chan.

## 2026-11-20 -- lock in character trainer nicknames
- Added a CI guard and sync protection so future Global imports or UmaTL syncs never overwrite character-specific trainer nicknames (`Tore-san`, `Tore-pi`, `Tore-chan`, `Tore-cchi`, etc.) back to plain "Trainer" or "T-Rain".
- Swept the last remaining "T-Rain" and hyphenated legacy nickname variants across 152 story files, 14 voice lines, and 10 text strings.
- Updated our local docs and translation scripts so new content uses each horsegirl's trainer nickname from the start.

## 2026-11-16 -- trainer nicknames are back
- Horsegirls call you what they call you in Japanese again: Tore-san, Tore-chan, Tore-kun, Tore-sama, Tore-dono, and the personal ones like Helios's Tore-pi and Vivlos's Tore-cchi.
- Plain "Trainer" stays wherever the Japanese just says trainer, or talks about "my trainer" or "her trainer".
- About 15,000 story lines and 700 voice lines updated.
- Known leftovers: lines where the English already used "you" instead of a trainer noun were left as-is, and 12 story files with mismatched block counts were skipped.

## 2026-11-15 -- JP 2026-11 update
- Added Daring Tact's debut story: 7 character episodes, 101 training-story scenes and 5 home-screen scenes, with all player choices restored.
- Translated 280 new master and UI strings: her profile, two new skills, a condition, a factor, race interview answers, gacha banners and League of Heroes labels.
- Translated 188 new voice lines, including her full home-screen set.
- Added Win Marilyn's name, reading, voice actor and outfit entries.

## 2026-11-09 -- adopt official Global wording
- Overlaid official Global English over 25,814 older strings: missions, event titles, items, race-menu labels, factors.
- 149 manually scaled labels kept as-is so the JP UI frames do not clip.
- Skills and Shared Data untouched; 422 Global-only keys skipped because JP has no such row.

# Changelog

## 2026-11-09 -- JP 2026-11 update
- Translated 84 new text strings: gacha banners, missions, item descriptions, event titles.
- Translated 46 new voice lines, all for Yukino Bijin's new city-girl outfit.
- Translated 6 new story chapters: Yukino Bijin's new episodes, two event stories, and one training story.

## 2026-11-07 -- Global update import
- Imported 14 new Global strings: LA concert scout banners and event-site buttons.
- Adopted Global's revised story and chapter titles, scout ticket dates, and 10 character lines.
- Replaced the Furlong Tower event synopsis with the new cafe event's story.

## 2026-10-28 -- Trainer address cleanup
- The trainer is now addressed as plain "Trainer" everywhere, like Global: "Trainer-san", "Trainer-kun", "Trainer-chan" and "Trainer-dono" are gone.
- Daitaku Helios now calls you "T-Rain", her official Global nickname.
- Durandal's knight speech is consistent: "my liege", "my King" and "my lord", no more mixing.

## 2026-10-28 -- NPC name corrections
- NPCs now use given-name-first English order, the same order Global uses everywhere.
- Fixed Kiyoko Hoshina (was "Takeshi Hoshina" in 56 files), Mei Satake, Ryoka Tsurugi, Tazuna Hayakawa, Riko Kashimoto and Rigantona.
- Akikawa is now "Director Akikawa" everywhere, matching Global; "Chairwoman" is gone.

## 2026-10-27 -- Uncap Crystals tutorial fit
- Scaled and reflowed the Uncap Crystals tutorial so it fits above the buttons.

## 2026-10-27 -- Skip confirmation text
- Translated the skip-to-results confirmation prompt.

## 2026-10-27 -- Hardcoded Required Lv. patch
- Added a reusable asset patch for the hardcoded Required Lv. label.

## 2026-10-27 -- Transmutation teaching setup
- Added the missing Transmutation settings header and auto-fill note.
- Reduced the Transmutation slot header to 45% so it fits the blue bar.

## 2026-10-27 -- Scenario type restrictions
- Added the missing restriction text on the scenario details screen.
- It now wraps properly instead of showing a stray newline escape on screen.

## 2026-10-26 -- Scenario tutorial pass
- Fixed the tutorial pages whose color tags the last reflow broke, then reflowed and rescaled them so each page fits its box: URA Finale intro, skill-hint tip, Archives, representative setup, Program Completion and the 11 scenario pages.
- Shortened the cramped labels (Program Completion targets, Program Lv. List, Horsegirl Details) so nothing overlaps.
- Scaled the Effect details, Lead Effects List and Transmuted buttons to fit.

## 2026-10-26 -- Error 102 guard
- Removed the 12 schedule keys that the upstream sync brought back.
- Sync now filters those keys so they cannot return.
- CI pins the 13-key exclusion list, and release builds reject any branch that contains one.

## 2026-10-26 -- Restore Global text after upstream sync
- Restored the rows the latest upstream sync overwrote, keeping Global wording first.

## 2026-10-26 -- Scenario screens: labels and layout
- Translated the Debut, Junior and Classic late-December phase headers.
- Shortened the Teaching and Performance Lead labels, then scaled the program names, buttons and effect cards so every column fits.
- Added the missing Transmutation Effect List title and kept the confirm screen inside its box.

## 2026-10-26 -- Scenario UI and story fixes
- Added 88 missing scenario menu strings from the Hachimi logs. Left out the one Error-102 key.
- Fixed 14 new story files where color-text entries were objects instead of strings; Hachimi can read them now.

## 2026-10-25 -- New JP scenario and support stories
- Translated 794 new text strings and 53 voice lines from the October JP update.
- Added 82 missing story timelines for the Goshiki Shuntaisai scenario and support cards, including the scenario prologue, choices, and color names.
- New terms use Goshiki Shuntaisai, Shuntaisai, and Azuma.
- Full audit found no untranslated story text. One leftover Japanese dash mark was replaced.
- Reflowed the five scenario program descriptions and set $(scale 85) so they fit the Details panel.
- Refit the 11 new scenario tutorial pages so their text fits the popup.
- All flavors get the new JP content. Flagship keeps Global wording for existing text.

## 2026-10-25 -- Global text and voice cleanup
- Put back 23,949 text entries that already matched Global before the UmaTL sync replaced them. Added 458 missing entries that both JP and Global have.
- Matched 39 voice lines to Global, wrapped to three lines or fewer. The Horseshoe Exchange keeps its Cleats wording.
- Race commentary already matched Global, so nothing changed.
- Flagship only. Community and Lore stay on UmaTL.

## 2026-10-24 -- Global condition names and text
- Matched 25 condition names and 27 descriptions to Global. All 27 conditions Global has now match; the 22 JP-only ones keep their current text.
- Flagship only. Community and Lore stay on UmaTL.

## 2026-10-23 -- Global trait names
- Matched 1,044 trait names to Global. All 1,345 traits Global has now match; the 1,211 JP-only ones keep their current names.
- Flagship only. Community and Lore stay on UmaTL.

## 2026-10-23 -- Global skill names on Flagship
- Restored 932 skill names to Global wording. Flagship now has 1,110 exact matches, or 1,122 once scale tags are ignored, with 19 scale tags.
- The UmaTL sync can no longer overwrite Global text on Flagship. Skill descriptions still keep exact SD math.
- Community and Lore keep their UmaTL names, and the Global sync skips skill names there.

## 2026-10-23 -- Last Global titles and voice lines
- Added the last 30 story titles and 1 song title from Global. Seven use scale tags to keep their old width.
- Shrank 45 Global voice lines to 85-95% so they fit in three lines instead of four or five.
- Fixed the Global "sp" typo in 1099/91010. Eighteen lines were still too long at 85%, so they keep the old text.

## 2026-10-21 -- Long shop labels
- Split 31 long shop labels over 26 columns into two lines, breaking before stars and rarity tags where possible.
- The 49-column Umabako ticket also uses scale 85.
- No wording changes. Index regenerated.

## 2026-10-21 -- Shop menu line breaks
- Restored the JP two-line layout for 11 exchange labels so they stop clipping.
- Fixed four Carnival Pts rows that still had a literal `\n`.
- No wording changes. Index regenerated.

## 2026-10-21 -- Tutorial row rewraps
- Rebuilt 380 tutorial rows with the same line structure as JP, using proportional widths.
- Kept the existing scale tags. No wording changes.
- Index regenerated.

## 2026-10-21 -- Character voice rewraps
- Rewrapped 11,444 character voice lines to two or three lines, matching the JP layout so the last line no longer clips.
- No wording changes. Index regenerated.

## 2026-10-21 -- Scale tags for wide UI
- Added scale tags to 1,049 UI strings that were too wide: 955 short labels at 85-98%, and 94 tutorial rows at 75-90%.
- Left rows that would need below 75% for a later rewording pass.
- Index regenerated.

## 2026-10-20 -- Global UI strings
- Filled 113 UI and menu strings from Global, including racewear, costumes, story titles, missions, level labels, and event text.
- Used official Global names instead of JP-English placeholders, such as MELTY GIFT becoming Melt Your Heart.
- Added scale tags to six compact labels. Longer titles were left unscaled.
- Index regenerated.

## 2026-10-20 -- Exchange currency as Cleats
- Changed the exchange menu to use "Cleats": Exchange Cleats, Cleats, and "following cleats".
- Pinned the three strings so UmaTL updates keep them.

## 2026-10-20 -- Horseshoe Exchange tutor bubble
- Wrapped the Horseshoe Exchange tutor bubble into three lines so it stops clipping.
- Pinned both lines so Global syncs keep the breaks.

## 2026-10-19 -- Global sync
- Adopted the latest Global text and voice lines: 89 UI strings and 240 voice lines.
- Checked story cutscenes, home dialogues, and song lyrics. All up to date.

## 2026-10-13 -- Colored text in story scenes
- Fixed colored text in about 4,800 story scenes that was still falling back to Japanese.
- Translated over 1,500 highlighted terms so they match the English dialogue.

## 2026-10-13 -- Duramente Halloween update
- Translated Duramente's Halloween costume story and voice lines.
- Added the new skills, missions, story titles, and event text from the JP update.
- Synced the latest Global improvements.

## 2026-09-30 -- Race commentary
- Added English for the new Phalaenopsis and Rose Kingdom G1 victory calls.

## 2026-09-30 -- Demon Empress & Black Knight King event
- Translated all eight chapters of the Demon Empress & Black Knight King event.

## 2026-09-30 -- Career stories
- Added Gold City and Taiki Shuttle career episodes.
- Translated four new seasonal event scenes.

## 2026-09-30 -- New voices and UI
- Added voice lines for Gold City, Taiki Shuttle, Mejiro Dober, Agnes Tachyon, Gentildonna, and others.
- Translated new skills, missions, titles, profiles, and UI text.

## 2026-09-29 -- Release cleanup
- Standardized release titles and download filenames across flavors.
- Cleaned up old tags and published the Text v16 packages.
- Updated the README download links.

## 2026-09-27 -- Umayuru and song update
- Translated the Umayuru: Full Gate! login bonus lines and stories.
- Added lyrics and text for Round and Round: Tracen Days, plus fan comments and story titles.

## 2026-09-26 -- Release checks
- Added integrity checks to catch missing or orphaned files before release.

## 2026-09-26 -- UI cleanup
- Fixed a Japanese line in home conversations.
- Added translated UI overlays for Factor Research, common menus, and race screens to Full.

## 2026-09-26 -- Error 102 fix
- Fixed Error 102 by keeping translated training schedule keys out of server payloads.

## 2026-09-26 -- Missing UI pass
- Added about 1,800 missing UI labels, buttons, and popups.
- Kept colors, tags, and player-name placeholders intact.

## 2026-09-26 -- Story fallback fix
- Fixed 90 story scenes that fell back to Japanese.
- Realigned choices and colored text in the affected scenes.

## 2026-09-25 -- Rose Kingdom highlights
- Translated the highlighted text in Rose Kingdom's story: race titles, academy terms, and names.

## 2026-09-23 -- Story choices
- Fixed Japanese choices in story events, including Taiki Shuttle's Must-Win Match.
- Restored missing highlights for race names and character titles.

## 2026-09-23 -- Line break fix
- Fixed literal `\n` text showing on screen instead of line breaks.
- Added checks to stop raw newline escapes from shipping.

## 2026-09-23 -- Global dialogue
- Translated the remaining dialogue, including Matikanetannhauser's birthday scene.
- Restored the hot spring raffle highlights.
- Sync now ignores empty Global lines so they cannot wipe existing text.

## 2026-09-19 -- Event choices
- Restored and translated over 72,000 event choices across 8,000+ scenes.
- Cleaned up remaining Japanese dialogue and speaker names.
- Added UI text found in gameplay logs.

## 2026-09-18 -- Rose Kingdom update
- Added full English for Rose Kingdom: story chapters and home voices.
- Translated the update's new voices, skills, and titles.
- Fixed Full downloads missing UI textures and movies.
- Added build checks and release workflows.

## 2026-09-17 -- Global sync and Error 102
- Fixed Error 102 caused by translated training schedule buttons.
- Synced thousands of Global career stories, home voices, and song lyrics.
- Replaced outdated UI textures and filled gaps in titles, skill text, and lore.

## 2026-09-16 -- Global dialogue and career UI
- Synced over 1,900 Global dialogue and voice lines.
- Translated Factor Research, Trainer Skills, and career UI.

## 2026-09-12 -- Name cleanup and release flavors
- Cleaned up character and support card names.
- Standardized horse names.
- Translated live race commentary.
- Split releases into Flagship, Community, Lore, Full, and Full-slim.

## 2026-09-10 -- Sync system
- Built the sync system for UmaTL, Global, and Gemini while keeping exact skill numbers.
- Synced career and home dialogue from Global.

## 2026-09-06 -- Story completion
- Finished the last 4,200 cutscenes. Every story is now in English.
- Added 938 lobby chats, 1,200 race lines, and 25 songs.

## 2026-09-05 -- Career and support stories
- Added 14,136 career events and 395 support card stories.
- Fixed choice positions and cleaned up character names.

## 2026-09-03 -- First release
- Released 94,000 translated strings, full voice lines, translated UI pictures, and PC/Android support.
