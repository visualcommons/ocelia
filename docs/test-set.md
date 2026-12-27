# Test Set Requirements

What a test set must hold before Ocelia chooses models by it. Web and stock photos cannot settle a choice: people do not photograph, or search, like the web. Counts marked **assumed** are a first proposal by the agent that wrote this page.

## Libraries

| Requirement | Minimum | Origin |
| --- | --- | --- |
| Whole libraries, unsorted, with near-identical bursts, blurry shots and screenshots left in | 20 people | Assumed |
| Regions | 6, with no more than a third of the people from one | Assumed |
| Photos per library | 2,000, over at least 2 years | Assumed |
| One large library | 100,000 photos | The target size |
| Dates kept | 95% of photos | Assumed |
| Places kept | 50% of photos, and the rest left empty on purpose | Assumed. Real libraries have gaps, and strict filters must be tested on them |
| Devices | iPhone and Android, at least 5 people each | Assumed |

## Breadth

Each row needs photos from at least 5 libraries and at least 100 photos in total (assumed).

| Group | Distinct things it must include |
| --- | --- |
| People | One person over years, children growing, groups, backs and profiles, masks and sunglasses, different skin tones and ages |
| Pets and animals | Two similar pets in one library, wildlife, zoo |
| Food | Home cooking, restaurant dishes, packaging, menus |
| Places | Home rooms, streets, landmarks, nature, the same place in different seasons |
| Events | Birthday, wedding, concert, sport, holiday, religious and local festivals |
| Documents | Receipt, ticket, ID-like card (invented), handwriting, whiteboard, business card |
| Screenshots | Chat, map, social post, shopping, error message, boarding pass, game, light and dark mode |
| Objects | Car, parking spot, serial number, clothes, furniture, small object in a large scene |
| Hard to see | Night, motion blur, backlight, reflections, accidental shots |
| Text in photos | Each script Ocelia supports: Latin, Han, kana, Hangul, Cyrillic, Devanagari, Arabic |

## Queries

| Requirement | Minimum | Origin |
| --- | --- | --- |
| Queries per language | 300, written by native speakers | Derived, below |
| Length | Half of them 1 or 2 words, a fifth of 5 or more | Assumed |
| Written by the library's owner | 100 per owner, from memory before looking | Assumed. This is the closest to real use |
| Queries with no matching photo | 10% | Assumed |

**Why 300.** Comparing two models on 4,866 English queries in experiment 009 gave intervals of about ±0.0075 nDCG@10. The width shrinks with the square root of the count, so 300 queries give about ±0.030, and ±0.020 needs about 680. Real queries may vary more.

Every query has one pattern:

| Pattern | Examples | What it tests |
| --- | --- | --- |
| Thing or scene | “dog”, “beach sunset” | Photo vectors |
| Person or pet | “mum”, “Mochi” | Names from the app |
| Place | “Kyoto”, “home” | Place condition |
| Time | “last summer”, “2019” | Date rules in each language |
| Event | “Anna's wedding” | People, time and look together |
| Text or document | “wifi password”, “receipt” | Keywords and look |
| Type | “screenshots”, “selfies” | Fields from the app |
| Action or feeling | “jumping”, “funny” | Photo vectors at their limit |
| Combination | “mum kyoto last summer” | Interpretation |
| Unclear | “paris”, “apple”, “may” | Honest alternatives |
| Untidy | Typos, no accents, two languages, Latin spelling of other scripts | Robustness |
| No match | “elephant” when there is none | Returning nothing |

## Judging

Mark every matching photo, not one per query. A general query such as “dog” may have hundreds. Also record the correct interpretation of each query, so that a wrong reading and a wrong ranking are told apart. Grading follows [search-quality.md](search-quality.md#query-sets-and-judgments).

## Consent

Everyone in a contributed photo agrees in writing to its use, and can withdraw. The set may stay private. Keeping data private removes the duty to publish it, not the need for permission to use it. This holds for training data too, and most of all for faces.

## Until this exists

An interim set comes from public Flickr libraries in YFCC100M: photos taken on phones, under CC BY or public domain terms, grouped by owner, with camera, date and place. Queries are written by an agent and matches are judged by a model, so it can show rough levels and large differences, and cannot approve a release. Its photos end in 2014, and it has no screenshots. Photos and owners are never published in this repository.
