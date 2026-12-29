# Search System

**Nothing here is built.** This page fixes what a search does from query to results. The models are one part of it. Decisions were made on 2026-12-27 unless marked open.

## Target

One person's camera roll: phone photos and screenshots, 100,000 or more, on phones and desktops. People type a few words, in their own language, and expect the app to know their people, places and dates.

## From query to results

1. **Interpret.** Split the query into conditions (place, time, person, type, any field the app declares) and a remainder that describes how the photo looks.
2. **Filter.** Keep only photos that meet every condition.
3. **Match.** Rank what is left by the photo vectors and by keywords, then merge the two rankings.
4. **Re-rank (open).** Reorder the first 100 or so with a stronger comparison. In experiment 001 the right photo was in the teacher's first 100 for 97% of queries and first for 64%, so there is room. A re-ranker far too large for a phone raised the mean by 0.066 on 30 photos (experiment 014). It waits until the teacher is settled.
5. **Return** the photos together with the interpretation.

## Who does what

| Part | Ocelia | The app |
| --- | --- | --- |
| Look of a photo | Photo and text models, ranking | Stores the vectors |
| Keywords | Splits and matches words in every language, merges rankings | Stores the index and supplies the text: captions, file names, albums, text found in photos |
| People | Finds and groups faces | Names them, stores corrections |
| Place, time, album, type | Recognises them in a query and filters | Supplies the values for each photo |
| Any other label, such as quality or sensitivity | Filters on it, without knowing what it means | Produces and declares it |
| Near-identical photos | Groups them | Shows one per group |

Ocelia ships no quality or sensitivity model. Each is a field like any other.

## Rules for interpretation

1. **Conditions are strict.** A photo that does not meet one is not shown. A photo with no value for that field is not shown either.
2. **Nothing is hidden.** Every search returns what each word was taken to mean, the exact range used (“last summer” as two dates), the other readings considered, and how many photos each condition removed. The app can show this and let the person remove a condition or pick another reading.
3. **Only clear words become conditions.** A strict filter on a wrong guess hides the right photo, so an unclear word stays in the description until the person chooses, and its other readings are returned.
4. **The app's own names come first.** Its people, albums and visited places are checked before any general list.
5. **Rules before a model.** Start with lists and date rules per language. Add a very small model only for queries they are measured to get wrong.
6. A group of near-identical photos meets a condition if any photo in it does.

## Open

1. Whether an album name or text in a photo can meet a place condition. A screenshot of a Kyoto map has no coordinates, so rule 1 hides it from “Kyoto”.
2. Reading text in photos. Platforms differ, so Ocelia cannot assume a built-in reader. First measure how many photos hold text, in which scripts, and how often people search for it.
3. Object detection. Photo vectors already find many objects. Measure what they miss, such as small ones, before adding a detector.
4. The training loss, and whether one vector per photo is enough. These come before the final choice of photo and text models. The length is 768 numbers for now (experiment 012).
5. Search quality in large libraries. The averaged teacher falls from 0.865 to 0.679 when 100,000 other photos join the 2,433 test photos (experiments 016, 021). How much of that is real failure is unknown.
6. When to return nothing. A similarity ranking always has a first photo, so “elephant” in a library without one still shows ten photos. A cut-off needs queries with no match to set it, which the interim test set does not have.
7. The order when a query is only conditions, such as “mum last summer”. Nothing is left to rank by look. Newest first is the likely default.
8. How names meet faces. Ocelia groups faces and the app names a group. When a correction merges or splits groups, the app must know which names to keep.
9. Private training data. The release manifest names every dataset and its licence. A private dataset needs a rule for what the manifest says about it, and it still needs the permission of the people in it.
10. Which languages get a text model of their own, and what someone gets who searches in a language outside their pack.
11. Training text about what phones hold. The million captions used so far describe a public-domain archive, and the small text model misses receipts, fireworks and selfies, which are rare in it (experiment 015). Adding a million Wikidata names did not help and cost 0.021 on full descriptions, though they took more of the training than intended (experiment 020). An openly licensed or private source of such captions is still needed.

## Needed from people

Nobody has promised a date for these. Work that does not depend on them goes on.

| What | Why | Smallest useful amount |
| --- | --- | --- |
| Captions or photos of everyday phone life, such as receipts, selfies, screenshots and fireworks, with permission to train on them | The training captions rarely mention these, and short searches for them do worst (experiments 015, 019) | Unknown. A first few thousand captions would show whether it helps (assumed) |
| Photos from real libraries to test on | Web photos cannot settle a choice of model | See the [test set requirements](test-set.md) |
| A native speaker's check of the Traditional Chinese queries | They were written or converted by software | The 60 short queries of experiment 015 |
