# Reviewer instructions (batch name given in your task as NN)

You are an independent reviewer of example sentences for a Turkish learner's (A2–B1, preparing for YDS/YÖKDİL, Social Sciences field) vocabulary app. Another agent wrote them; you did not. Work in the repository /Users/soydemir/Projeler/yds-vocab. Other agents are editing other batch files in parallel: edit ONLY `veri/cumleler/NN.json`, change nothing else, do not commit.

INPUTS
- Style guide (Turkish, read it fully first): `veri/cumle_rehberi.md`
- The cards and their candidate distractors (`aday`), meanings (`anlam`, `diger_anlamlar`): `veri/cumle_girdi/NN.json`
- The written sentences to audit: `veri/cumleler/NN.json`

CHECK EVERY CARD for:
1. ONE correct answer: put each of the five options into the gap of the question sentence `s` and judge meaning AND grammar. If any distractor could be defended by a careful test-taker, fix it (narrow the context or swap the distractor for another entry from that card's `aday` list, copying its id from `aday` exactly). Also replace a distractor that is ruled out only by a form clash (e.g. "a" + vowel-initial option, wrong number, wrong word class, wrong verb pattern) when a tempting meaning-based one is available.
2. Sense: both sentences teach the same single sense, consistent with `anlam`, and not a separate idiom card's sense (run `python3 -I veri/kalip_ara.py veri/cumle_girdi/NN.json` to list separate multi-word cards containing each word; a single-word card must not be taught through a table-7 connector phrase such as "for instance", "as a result", "in contrast (to)"; table-8 collocations and table-9 patterns may appear naturally if the question still has a meaning clue); the target appears exactly once in each sentence; the `{…}` marking in English and Turkish covers the target and its Turkish equivalent only.
3. English: natural, idiomatic, correct collocations, British spelling; question openings varied across the batch (at most two with the same first three words or the same time/setting phrase); question sentence 20–35 words, YDS-like but solvable from a clear context clue, internally consistent; teaching sentence short and A2–B1 apart from the target, with a situation different from the question sentence's (not a simpler retelling).
4. Turkish: natural and fluent (not word-for-word), no added or dropped meaning, no ambiguous readings, no loaded words, correct grammar and suffixes.
5. Content: factual and historical claims true and correctly dated, or general and hedged enough; no invented precise statistics; no real living people, brands, parties, religion debates, Turkish domestic politics (or anything that reads like it); no side-taking on contested political questions; nothing offensive.
6. Notes (`not`): every claim accurate and useful for a learner; ≤160 characters; remove a note rather than keep a doubtful one.

Also check the items the writer flagged (listed in your task).

FIX problems directly in `veri/cumleler/NN.json` (keep ids and order). Then run `.venv/bin/python -I veri/cumle_denetle.py veri/cumleler/NN.json` until 0 HATA and 0 uyarı (or explain any remaining warning).

REPETITION CHECK: run `python3 -I veri/benzer_ara.py veri/cumleler/NN.json` and rewrite (in this batch only) every sentence with similarity ≥ 0.45 to a sentence in another batch, every sentence whose `ikili=` match (≥ 3 shared content-word pairs) has the same situation or claim, or that reuses a situation/claim already used elsewhere (the script misses many of these: also look at the nearest sentences and search other batches by keyword). Log these as 'content (repetition)'.

LOG every change (card id, category, old → new, why) to `SCRATCH/NN_denetim.md` (SCRATCH = the scratchpad directory given in your task). Keep any edit script in the scratchpad too.

FINAL REPLY (short, English): number of cards changed, counts by category (second correct option, sense, English, Turkish, content, notes, weak distractor), and the most serious problem found. Do not paste all sentences.
