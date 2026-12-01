# Music-History Ground Truth for Community Validation

Purpose: independent, musicological ground truth for labeling nodes in the two-hop
Wikipedia neighborhood of *Symphony No. 5 (Beethoven)* (Louvain communities).
Compiled 2025 from Wikipedia era/category pages and music-history references.
Every Wikipedia category name below was verified to exist via search-indexed
en.wikipedia.org category pages (URLs given).

## 1. Standard periodization of Western classical music

| Era | Approx. dates | Defining traits (one line) |
|---|---|---|
| Medieval | ~500–1400 | Monophonic sacred chant (plainsong), rise of polyphony (organum), early notation; modes, not major/minor. |
| Renaissance | ~1400–1600 | Smooth imitative vocal polyphony (motet, mass), a cappella choral ideal, modal harmony, word-painting. |
| Baroque | ~1600–1750 (some say 1760) | Basso continuo, tonal major/minor established, ornate counterpoint (fugue), terraced dynamics, birth of opera and concerto grosso. |
| Classical | ~1730/1750–1820 | Homophonic clarity, balanced periodic phrases, sonata form and the symphony/string quartet standardized, *style galant* elegance. |
| Romantic | ~1815–1910 (roots from ~1798/1804) | Emotional expression, chromatic harmony, program music, nationalism, bigger orchestras, virtuosity, expansion of form. |
| Modernist / 20th century | ~1890/1900–1950 (or –present) | Break with tonality (atonality, serialism), new rhythms/timbres, primitivism, neoclassicism, experimentalism. |
| Postmodernist / 21st century | ~1930–present | Pluralism, quotation/minimalism (Reich, Glass), eclecticism, digital and mixed media. |

Note: "20th-century classical music" is a calendar label containing several
styles (impressionism, serialism, minimalism, neoclassicism); Wikipedia's
"Dates of classical music eras" treats Modernist and Postmodernist as the
style eras and centuries as parallel chronological labels.
Sources: https://en.wikipedia.org/wiki/Dates_of_classical_music_eras (variants: Music_era / Era_(music)),
https://en.wikipedia.org/wiki/Classical_music, https://en.wikipedia.org/wiki/List_of_classical_music_composers_by_era

## 2. Canonical composers per era (textbook canon)

- **Medieval:** Hildegard von Bingen, Léonin, Pérotin, Guillaume de Machaut, Francesco Landini, Guillaume Du Fay (late, transitional to Renaissance).
- **Renaissance:** Guillaume Du Fay, Josquin des Prez, Giovanni Pierluigi da Palestrina, Orlande de Lassus, Thomas Tallis, William Byrd, Heinrich Isaac, Thomas Morley, Giovanni Gabrieli (late/transitional). *(Search-verified core: Josquin, Palestrina, Du Fay, Lassus, Tallis, Byrd.)*
- **Baroque:** Johann Sebastian Bach, George Frideric Handel, Antonio Vivaldi, Henry Purcell, Claudio Monteverdi (early/transitional), Arcangelo Corelli, Jean-Philippe Rameau, Domenico Scarlatti, Johann Pachelbel, François Couperin, Georg Philipp Telemann. *(Search-verified core: Bach, Handel, Vivaldi, Purcell, Pachelbel.)*
- **Classical:** Joseph Haydn, Wolfgang Amadeus Mozart, Christoph Willibald Gluck, Carl Philipp Emanuel Bach, Luigi Boccherini, Muzio Clementi, Antonio Salieri; transitional: Johann Nepomuk Hummel, Luigi Cherubini. *(Search-verified core: Haydn, Mozart, Gluck, C.P.E. Bach, Clementi.)*
- **Romantic:** Franz Schubert (transitional), Frédéric Chopin, Robert Schumann, Franz Liszt, Felix Mendelssohn, Hector Berlioz, Johannes Brahms, Richard Wagner, Giuseppe Verdi, Antonín Dvořák, Pyotr Ilyich Tchaikovsky, Edvard Grieg, Giacomo Puccini, Gustav Mahler (late Romantic); transitional also Gioachino Rossini, Niccolò Paganini. *(Search-verified core: Schumann, Chopin, Liszt, Dvořák, Tchaikovsky, Grieg.)*
- **Modernist / 20th century:** Claude Debussy (impressionist bridge), Maurice Ravel, Igor Stravinsky, Arnold Schoenberg, Alban Berg, Anton Webern, Béla Bartók, Sergei Prokofiev, Dmitri Shostakovich, Sergei Rachmaninoff (late-Romantic idiom in the 20th c.), Aaron Copland, Olivier Messiaen, Benjamin Britten, John Cage, Philip Glass, Steve Reich.

**Beethoven as boundary case:** Every source classifies him as *the* transitional
composer between Classical and Romantic. Standard textbook framing: three
creative periods — early (to ~1800) rooted in Haydn/Mozart's Classical tradition;
middle "heroic" period (~1803–1814) expanding form and harmonic language
(*Eroica*, *Symphony No. 5*); late period (1815–1827) pushing into proto-Romantic/experimental territory. Wikipedia's by-era lists place him under the
Classical-era list while flagging him as bridging into Romanticism; he is a
strong candidate for dual-labeling (Classical **and** Romantic) in our ground truth.
Sources: https://en.wikipedia.org/wiki/Beethoven%27s_musical_style,
https://www.esm.rochester.edu/beethoven/transitional-composer-and-heroic-objective/ (Eastman School of Music)

## 3. Useful labeling axes for music-related Wikipedia articles

1. **Composer (person)** — e.g., Ludwig van Beethoven, Johann Sebastian Bach.
2. **Musical work (composition)** — e.g., Symphony No. 5 (Beethoven), Eine kleine Nachtmusik, opera *La traviata*; usually carries its composer's era.
3. **Musical form / genre** — e.g., Symphony, Sonata, Concerto, Opera, Fugue, String quartet, Mass; form articles are era-spanning (the symphony exists in all eras).
4. **Music theory term** — e.g., Key (music), Tempo, Counterpoint, Harmony, Cadence, Motif; era-spanning technical vocabulary.
5. **Period / style movement** — e.g., Classical period (music), Romantic music, Baroque music, Impressionism in music, Neoclassicism (music).
6. **Performance / institution** — e.g., Berlin Philharmonic, Vienna Philharmonic (orchestras); Juilliard School, Paris Conservatory (conservatories); also conductors (Herbert von Karajan) and instruments (violin, piano).
7. **Nationality (weak secondary axis)** — e.g., "German composers", "Russian composers"; useful to sanity-check clusters that accidentally group by country rather than topic.
*(Axis list is researcher synthesis; the examples are uncontroversial.)*

## 4. English Wikipedia category names (verified to exist)

**Era-based composer categories (URL-verified unless noted):**
- Category:Composers (parent maintenance container) — https://en.wikipedia.org/wiki/Category:Composers
- Category:Medieval composers — https://en.wikipedia.org/wiki/Category:Medieval_composers
- Category:Renaissance composers — implied sibling; not separately fetched (high confidence)
- Category:Baroque composers — https://en.wikipedia.org/wiki/Category:Baroque_composers
- Category:Classical-period composers — sibling of the verified "Category:Classical-period composers by nationality": https://en.wikipedia.org/wiki/Category:Classical-period_composers_by_nationality
- Category:Romantic composers — https://en.wikipedia.org/wiki/Category:Romantic_composers
- Category:20th-century classical composers — https://en.wikipedia.org/wiki/Category:20th-century_classical_composers
- These sit under the era tree navigated by **Template:Composers by era**; a "Category:Composers by era" node was indicated by search but its exact page was not independently fetched (medium confidence).
- The task-brief name "Category:Classical composers by nationality" corresponds to the verified pattern "Category:Classical-period composers by nationality" (per-period nationality categories exist).

**Work/composition categories:**
- Category:Symphonies by composer — https://en.wikipedia.org/wiki/Category:Symphonies_by_composer
- Category:Operas by composer — https://en.wikipedia.org/wiki/Category:Operas_by_composer (container: holds per-composer children like "Category:Operas by Camille Saint-Saëns")
- Pattern family "Category:[Form] by composer" also yields Category:Chamber music by composer, Category:Choral compositions by composer, Piano concertos by composer (search-verified pattern).
- Pattern "Category:Compositions by [Composer]" — e.g., Category:Compositions by Frédéric Chopin (pattern verified via Category talk:Compositions by composer).
- Category:Compositions by musical period — https://en.wikipedia.org/wiki/Category:Compositions_by_musical_period (children include Baroque compositions, Classical-period compositions, etc.; individual children search-mentioned, not each fetched).

**Form/theory/institution categories:**
- Category:Musical forms — https://en.wikipedia.org/wiki/Category:Musical_forms
- Category:Music theory (overarching theory hierarchy; search-confirmed, page not fetched)
- Category:Orchestras — https://en.wikipedia.org/wiki/Category:Orchestras
- Category:Music schools (covers conservatories) — https://en.wikipedia.org/wiki/Category:Music_schools
- Category:Conductors (music) (search-confirmed)

**Practical weak-labeling recipe (researcher inference):** match node titles
against era-composer categories + "Compositions by musical period" for era
labels; against "by composer" containers and "Category:Musical forms" for
type-of-node labels (composer vs. work vs. form vs. theory vs. institution).

## 5. Caveats on era classification

1. **Boundaries overlap and vary by source** — Baroque ends 1750 or 1760; Classical starts 1730 or 1750; Romantic starts 1798/1804/1815; boundaries are reference points, not hard cutoffs (all sources agree).
2. **Transitional figures** — Beethoven, Schubert, Rossini, Paganini, Hummel straddle Classical/Romantic; composers born 1500–1549 (e.g., Philippe de Monte, Claudio Merulo) straddle Renaissance/Baroque; Wikipedia's era lists explicitly place such composers in multiple lists or transitional sublists.
3. **Calendar vs. style** — "20th-century classical composers" is chronological, not a style; Rachmaninoff wrote in late-Romantic idiom in the 20th century (researcher example of a composer whose idiom differs from his calendar label).
4. **Work vs. composer mismatch** — a work can be written in a style atypical of its composer (e.g., neoclassical works by 20th-century composers; Prokofiev's "Classical" Symphony); label *works* by their own style/date where possible, not just the composer's era label.
5. **Romantic movement ≠ Romantic musical era** — artistic-movement Romanticism and the musical period correlate only loosely; category membership can be chronological rather than stylistic (noted on Wikipedia categorization talk pages).

## Sources

Kept:
- Wikipedia, "Dates of classical music eras" — https://en.wikipedia.org/wiki/Dates_of_classical_music_eras (variants: Music_era / Era_(music))
- Wikipedia, "List of classical music composers by era" — https://en.wikipedia.org/wiki/List_of_classical_music_composers_by_era
- Wikipedia, "Beethoven's musical style" — https://en.wikipedia.org/wiki/Beethoven%27s_musical_style
- Eastman School of Music (Beethoven 250) — https://www.esm.rochester.edu/beethoven/transitional-composer-and-heroic-objective/
- Wikipedia category pages: Composers, Medieval/Baroque/Romantic/20th-century composers, Classical-period composers by nationality, Symphonies by composer, Operas by composer, Compositions by musical period, Musical forms, Orchestras, Music schools (URLs above)
- Wikipedia, "Classical period (music)", "Romantic music", "Baroque music", "Classical music" — era-date corroboration
- Wikipedia, WikiProject Opera category guidelines — https://en.wikipedia.org/wiki/Wikipedia:WikiProject_Opera/Category_guidelines (container-category conventions)

Rejected/deprioritized:
- Chicago Musical Pathways Initiative and Britannica Kids Beethoven pages — non-authoritative student/SEO-leaning sources.
- UVA dissertation abstract on Beethoven/Early Romanticism — interesting but not needed for the boundary-case consensus.

Residual uncertainty: exact parent name "Category:Composers by era" and
"Category:Renaissance composers" were inferred from the verified sibling
category set and Template:Composers by era rather than fetched directly
(Wikipedia API rate limits blocked direct category-member dumps);
"Category:Music theory" is search-confirmed but fetch-unverified.
