# Bhagavad Gītā Sanskrit reference

Chapters 2–18 contain **653 numbered verses**, plus **13.0**. Each verse has two printed lines. The website files contain 1,308 lines in each format.

## Sources

- **IIT** — Heritage IIT Kanpur Gītā Supersite, primary Sanskrit mūlam in Devanagari. The verse URL is [`/SBG/2.1?script=dv`](https://heritage.iitk.ac.in/SBG/2.1?script=dv). The site reader fetches [`/api/SBG/batch/?refs=…`](https://heritage.iitk.ac.in/api/SBG/batch/?refs=2.1%2C2.2). The batch responses are cached under `src/iit-*.json.gz`. The [Heritage Content Access Licence](https://heritage.iitk.ac.in/license) identifies the ancient source text and source-only transliterations as public domain. The output uses the Sanskrit mūlam.
- **Besant** — Annie Besant, *The Bhagavad-Gita, or The Lord’s Song*, fourth edition, G. A. Natesan & Co., Madras, 1922. A separate printed Devanagari witness, compared in its entirety from the [Wikisource transcription, Discourses 1–18](https://en.wikisource.org/wiki/Bhagavad-Gita_(Besant_4th)), with the [original edition scan](https://en.wikisource.org/wiki/Index:Bhagavad_Gita_-_Annie_Besant_4th_edition.djvu) as provenance. The 1922 book is public domain and the Wikisource transcription is CC BY-SA 4.0. “Besant” in the collation refers to what the digital transcription displays. Orthographic mistakes there may come from the printed book or the transcription.
- **GRETIL** — [BORI Mahābhārata critical text, Bhīṣmaparvan 23–40](https://gretil.sub.uni-goettingen.de/gretil/1_sanskr/2_epic/mbh/ext/bhgce__u.htm), via the e-text prepared by Muneo Tokunaga and collaborators and revised by John Smith. This Latin-script comparison witness identifies its terms as reference use only and defers to the source-file terms. It contains 700 numbered verses.
- **Stotra** — [StotraSamhita Sanskrit edition, `gita.tex`](https://github.com/stotrasamhita/gita/blob/fbd00850b035802af2aa0c2e0424b45dc2ecc8ea/gita.tex). Its repository cites edition and proofreading work that included Śaṅkara’s Bhāṣya and Gita Press padaccheda. The source has no standalone licence file. The [frontmatter](https://github.com/stotrasamhita/gita/blob/fbd00850b035802af2aa0c2e0424b45dc2ecc8ea/frontmatter.tex) has a commented-out personal-use notice for electronic PDF distribution. Used for collation and chapter titles. It has 700 active verse entries and gives Arjuna’s extra question in comments.
- **Dataset** — [`gita/gita` Devanagari data at `c6fce39`](https://github.com/gita/gita/blob/c6fce39595445768876ddbb8d1268a9c935e1d2b/data/verse.json) and its [chapter titles](https://github.com/gita/gita/blob/c6fce39595445768876ddbb8d1268a9c935e1d2b/data/chapters.json). The repository uses the [Unlicense](https://github.com/gita/gita/blob/c6fce39595445768876ddbb8d1268a9c935e1d2b/LICENSE). Its Devanagari shares distinctive errors and spacing with IIT, so the two count as one stream of textual support.
- **Gita Press** — *Śrīmadbhagavadgītā*, Gita Press, Gorakhpur, with the simple Hindi gloss and large print (code 18). The [MLSU-hosted publisher PDF](https://mlsu.ac.in/econtents/3959_Shrimad%20Bhagvad%20Gita%20-%20%28Sanskrit%20and%20Explanation%20in%20Hindi%29.pdf) provided chapter colophons and targeted checks of readings. The downloaded PDF gives no open licence for the modern edition. Page numbers in the notes refer to PDF pages, counting the cover as page 1. For chapter-title variants see also [Gaudiya Grantha Mandira’s Devanagari root text at IGNCA](https://ignca.gov.in/sanskrit/bhagavad_gita_complete_text_d.pdf).
- **Prosody** — [Om Nīrav’s verse-by-verse scansion](https://sahityapedia.com/post/284376/) independently identifies the extra syllables in 2.6, 2.29, 8.10, 11.1 and 15.3. GRETIL signals the quarter-verse breaks for the longer metres. [Amba Kulkarni’s Sanskrit metre notes](https://sanskrit.uohyd.ac.in/faculty/amba/PUBLICATIONS/Lectures/IIT-Ropar/Material/Vedic_chanting/introduction_to_vedic_chanting.pdf) describe the normal pāda lengths and mixtures.

## Method

The chapter counts follow the 700-verse Gita Press and BORI concordance. IIT, Besant and the dataset run from 13.1 to 13.35. Their opening question is 13.0 here, with `unnumbered: true`, and each subsequent number is shifted down by one. GRETIL and the Gita Press printing start chapter 13 with Kṛṣṇa’s reply. The 653 numbered verses and the extra verse were individually matched in both Devanagari witnesses.

The text follows IIT’s token spacing and words where corroborated or supported by the Gita Press reading. The targeted repairs below restore independently attested words and fix encoding or line-wrap damage. The output pairs the first two and last two pādas into printed half-verses, preserves the source danda glyphs in `deva`, and removes verse labels because `num` supplies the website’s numbering. Speaker tags represent printed announcements and sit on the first line they introduce.

The build transliterates each printed word with `indic-transliteration` and emits lowercase NFC. Inside a word an anusvāra before a stop is resolved to its class nasal. Every other anusvāra is rendered `ṁ`, including at a token boundary. The chandrabindu at 18.71 is represented by `ṁ` in IAST and remains a chandrabindu in Devanagari. Elision is marked by an ASCII apostrophe. An optional avagraha after an already long coalesced vowel, as in 1.28 and 1.47, is implicit in the Unicode vowel for the IAST display. The Devanagari keeps the source avagraha.

Collation ignores punctuation, verse citations, spacing, avagraha, mechanically equivalent nasal spellings, optional consonant doubling, and a locally enumerated set of pausal or continuous-sandhi spellings of the same terms. Other differences in words, case endings, vowel length, word order, and dropped text are shown in the apparatus. Both the original forms and the corresponding choices remain auditable in the cached responses and the build script. The comparison is an edition-level collation of these witnesses.

The Python scripts were run with `-I` in a `uv`-created virtual environment. To reproduce from the cached files, use:

```sh
.venv/bin/python -I scripts/build.py
```

For a fresh cache, use `scripts/fetch.py` before the build. The fetcher keeps two workers, pauses between requests, respects a numeric `Retry-After`, and reuses completed downloads. The build never executes data from the cache.

## Chapter 1 calibration

The same build produces a chapter 1 object identical to the reviewed file, including all **94 IAST lines**, six speaker flags, meter labels and the colophon. The input chapter 1 files were read in place.

- At **1.20 line 1**, IIT and the dataset print `व्यवस्थितान् दृष्ट्वा`. Besant prints `व्यवस्थितान्दृष्ट्वा`, which matches the reviewed `vyavasthitāndṛṣṭvā`. The calibration uses that printed line.
- At **1.21 and 1.28**, IIT and the dataset put Arjuna’s announcement before the whole verse. Besant puts it before line 2, immediately before Arjuna’s speech, matching the reviewed placement. The stanza wording follows the main stream as described in the apparatus.
- At **1.28** and **1.47**, IIT writes avagraha after long `ā` in the first line. The same coalescence rule applied to every chapter yields the reviewed `parayāviṣṭo` and `evamuktvārjunaḥ`. At **1.26**, transliterating the legacy long-vocalic encoding as `ṝ` yields the reviewed `pitṝnatha` and `bhrātṝnputrān…`. IIT’s last verse of chapter 1 omits the terminal verse label. Its reference in the source response identifies the same text.

## Colophons

The template follows the live chapter 1 form, including its spaced `gītāsu upaniṣatsu`, `oṁ tatsaditi`, and `nāma <ordinal>'dhyāyaḥ`. Chapter titles follow the Gita Press list and colophons, with site orthography. Where a print joins `nāma` to a following ordinal beginning in `a`, the site template keeps the two words.

| Chapter | Title in the reference | Attested alternatives |
| --- | --- | --- |
| 4 | Jñānakarmasaṁnyāsayoga | Jñānavibhāgayoga in Besant and the IGNCA root-text heading |
| 5 | Karmasaṁnyāsayoga | Saṁnyāsayoga in Besant |
| 6 | Ātmasaṁyamayoga | Dhyānayoga in `gita/gita` and Ādhyātmayoga in Besant |
| 7 | Jñānavijñānayoga | Jñānayoga in Besant |
| 13 | Kṣetrakṣetrajñavibhāgayoga | Prakṛtipuruṣavivekayoga in the IGNCA root-text heading |
| 18 | Mokṣasaṁnyāsayoga | Saṁnyāsayoga in Besant and Mokṣayoga in the IGNCA root-text heading |

## Meter and irregular lines

A written vowel nucleus counts as one syllable. `ai` and `au` each count as one. Speaker rubrics and colophons are outside the verse counts. Anuṣṭubh usually scans 8+8 per printed line and triṣṭubh 11+11. The `triṣṭubh` code includes eleven-syllable varieties such as indravajrā and upendravajrā and their upajāti mixtures. Four pādas occur in every included verse, including 13.0, so every output verse has two lines. No entire verse scans as four twelve-syllable jagatī pādas.

| Reference | Line counts | Reading and scansion |
| --- | --- | --- |
| 2.6 | **24 / 22** | Jagatī–triṣṭubh, **12+12 / 11+11**. Both `na caitadvidmaḥ kataranno garīyo` and `yadvā jayema yadi vā no jayeyuḥ` have 12 vowels. The printed conjunct across the third-to-fourth pāda boundary is read continuously as `jijīviṣāmaste'vasthitāḥ`. |
| 2.29 | **23 / 22** | Triṣṭubh with a 12-syllable second pāda, **11+12 / 11+11**. The extra vowel is in `āścaryavadvadati tathaiva cānyaḥ`. Rejoining the split `m` at the pāda boundary leaves this count intact. |
| 8.10 | **22 / 23** | Triṣṭubh with a 12-syllable last pāda, **11+11 / 11+12**. The last pāda reads `sa taṁ paraṁ puruṣamupaiti divyam`. |
| 11.1 | **17 / 16** | Anuṣṭubh with a 9-syllable opening pāda, **9+8 / 8+8**. The opening `madanugrahāya paramaṁ` scans `ma-da-nu-gra-hā-ya pa-ra-maṁ`. |
| 15.3 | **23 / 22** | Triṣṭubh with a 12-syllable opening pāda, **12+11 / 11+11**. `na rūpamasyeha tathopalabhyate` has 12 nuclei. The reading `suvirūḍhamūlamasaṅgaśastreṇa` in the next line preserves the source’s word sequence across its wrap. |

## Editorial uncertainties

- At contested places such as 2.26, 8.7, 18.28, and 18.68 the selected reading follows the Gita Press print and remains a choice among attested forms. The apparatus preserves the alternative.
- The site’s existing one-token-per-printed-word policy follows the source’s visible spacing. Editions can join or break compounds and external sandhi differently, so spacing cannot function as a universal morphological segmentation.
- The verse table compares the named editions. Its scope is the named editions and the targeted Gita Press checks. The colophon labels give attested conventional names, with a documented variant where checked.

## Encoding and source layout repairs

The parser reunited split words and repaired recurrent digital glyph errors using the independent witnesses. Gita Press reproduces the typeset pāda wraps at 2.6 and 2.29 on PDF pp. 26 and 33. At 6.32 and 16.1 the output uses the continuous sandhi printed in Gita Press (pp. 93 and 200).

| Issue | References |
| --- | --- |
| long vocalic ṝ encoded as short ṛ with nukta | 1.26, 9.25, 10.29 |
| wrap inside a sandhi spelling | 2.6, 2.20, 2.22, 2.29, 9.20, 11.15, 11.17, 11.29, 11.30, 11.38, 11.46, 11.48, 15.3, 15.5 |
| duplicated r in śṛṇ- | 2.29, 10.1, 10.18, 13.3, 16.6, 17.2, 17.7, 18.4, 18.29, 18.36, 18.64, 18.71 |
| short-i mātrā order | 3.2, 3.18, 3.25, 6.40, 7.17, 7.24, 10.14, 11.6, 11.22, 12.17, 13.4, 13.9, 13.10, 14.26, 16.11, 17.17, 18.6, 18.40, 18.68, 18.69 |
| stray nukta on o | 4.31 |
| colon used as a visarga glyph | 17.25 |

## Textual apparatus

**57 verse locations** in the delivered chapters (60 with chapter 1) have at least one recorded textual discrepancy across the five witnesses to the numbered text. IIT and Besant alone differ at **34** of the delivered verse locations after the same normalization. Here a location is a numbered verse, or the extra 13.0. In the table the suffix after the last dot identifies the printed line. Each group of witnesses shares the displayed alternative after normalization.

| Verse and line | Recommended IAST | Other readings | Basis for choice |
| --- | --- | --- | --- |
| 1.28.2 | `dṛṣṭvemaṁ svajanaṁ kṛṣṇa yuyutsuṁ samupasthitam` | GRETIL — `dṛṣṭvemān svajanān kṛṣṇa yuyutsūn samavasthitān` | The reviewed singular construction agrees with IIT, Besant and Stotra. GRETIL uses plural objects and a different participle. |
| 1.34.2 | `mātulāḥ śvaśurāḥ pautrāḥ śyālāḥ sambandhinastathā` | GRETIL — `mātulāḥ śvaśurāḥ pautrāḥ syālāḥ saṁbandhinas tathā`<br>Dataset — `mātulāḥ ścaśurāḥ pautrāḥ śyālāḥ sambandhinastathā` | IIT and Besant agree on the kinship terms śvaśurāḥ and śyālāḥ. Stotra also agrees. |
| 1.37.1 | `tasmānnārhā vayaṁ hantuṁ dhārtarāṣṭrānsvabāndhavān` | GRETIL — `tasmān nārhā vayaṁ hantuṁ dhārtarāṣṭrān sabāndhavān` | IIT, Besant and Stotra agree on svabāndhavān (“their own relatives”). The critical text has sabāndhavān. |
| 2.3.1 | `klaibyaṁ mā sma gamaḥ pārtha naitattvayyupapadyate` | Besant — `klaivyaṁ mā sma gamaḥ pārtha naitattvayyupapadyate` | Gita Press p. 25, GRETIL and Stotra confirm klaibyaṁ and the imperative uttiṣṭha. |
| 2.3.2 | `kṣudraṁ hṛdayadaurbalyaṁ tyaktvottiṣṭha parantapa` | Besant — `kṣudraṁ hṛdayadaurbalyaṁ tyaktvottiṣṭa parantapa` | Gita Press p. 25, GRETIL and Stotra confirm klaibyaṁ and the imperative uttiṣṭha. |
| 2.5.1 | `gurūnahatvā hi mahānubhāvān śreyo bhoktuṁ bhaikṣyamapīha loke` | GRETIL — `gurūn ahatvā hi mahānubhāvāñ / śreyo bhoktuṁ bhaikṣam apīha loke` | Gita Press p. 26 and both Devanagari witnesses support bhaikṣyam. GRETIL reads the parallel noun bhaikṣam. |
| 2.9.1 | `evamuktvā hṛṣīkeśaṁ guḍākeśaḥ parantapa` | Besant, Stotra — `evamuktvā hṛṣīkeśaṁ guḍākeśaḥ parantapaḥ` | Gita Press p. 28 and GRETIL support parantapa as a vocative. Besant and Stotra print the nominative epithet. |
| 2.26.2 | `tathāpi tvaṁ mahābāho naivaṁ śocitumarhasi` | Besant, GRETIL — `tathāpi tvaṁ mahābāho nainaṁ śocitumarhasi` | Gita Press p. 33 and Stotra support naivaṁ (“thus”). Besant and GRETIL have nainaṁ (“this one”). |
| 2.33.1 | `atha cettvamimaṁ dharmyaṁ saṅgrāmaṁ na kariṣyasi` | IIT, Dataset — `atha caittvamimaṁ dharmyaṁ saṅgrāmaṁ na kariṣyasi` | Gita Press p. 35 and the independent witnesses support cet, the conditional particle required here. |
| 2.41.1 | `vyavasāyātmikā buddhirekeha kurunandana` | Besant — `vyayasāyātmikā buddhirekeha kurunandana` | The recommended reading agrees with IIT, GRETIL, Stotra. |
| 2.64.1 | `rāgadveṣaviyuktaistu viṣayānindriyaiścaran` | Besant — `rāgadveṣaviyuktaistuṁ viṣayānindriyaiścaran` | The recommended reading agrees with IIT, GRETIL, Stotra. |
| 3.2.1 | `vyāmiśreṇeva vākyena buddhiṁ mohayasīva me` | GRETIL — `vyāmiśreṇaiva vākyena buddhiṁ mohayasīva me` | Gita Press p. 48, Besant and Stotra support vyāmiśreṇeva, with iva. GRETIL reads eva. |
| 3.8.2 | `śarīrayātrāpi ca te na prasiddhyedakarmaṇaḥ` | Besant, GRETIL — `śarīrayātrāpi ca te na prasidhyedakarmaṇaḥ` | Gita Press p. 50 and Stotra support prasiddhyed. Besant and GRETIL write prasidhyed. |
| 3.43.1 | `evaṁ buddheḥ paraṁ buddhvā saṁstabhyātmānamātmanā` | Besant — `evaṁ buddheḥ paraṁ budhvā saṁstabhyātmānamātmanā` | The recommended reading agrees with IIT, GRETIL, Stotra. |
| 4.6.2 | `prakṛtiṁ svāmadhiṣṭhāya sambhavāmyātmamāyayā` | Besant — `prakṛtiṁ svāmadhiṣṭāya sambhavāmyātmamāyayā` | The recommended reading agrees with IIT, GRETIL, Stotra. |
| 4.14.2 | `iti māṁ yo'bhijānāti karmabhirna sa badhyate` | Besant — `iti māṁ yo'bhijānāti karmabhirna sa baddhyate` | The recommended reading agrees with IIT, GRETIL, Stotra. |
| 4.29.1 | `apāne juhvati prāṇaṁ prāṇe'pānaṁ tathāpare` | IIT, Dataset — `apāne juhvati prāṇa prāṇe'pānaṁ tathāpare` | Stotra and GRETIL support the accusative prāṇaṁ and ruddhvā. Besant also supports the accusative and has the single-d rudhvā. |
| 4.29.2 | `prāṇāpānagatī ruddhvā prāṇāyāmaparāyaṇāḥ` | Besant — `prāṇāpānagatī rudhvā prāṇāyāmaparāyaṇāḥ` | Stotra and GRETIL support the accusative prāṇaṁ and ruddhvā. Besant also supports the accusative and has the single-d rudhvā. |
| 5.8.2 | `paśyañśṛṇvanspṛśañjighrannaśnangacchansvapañśvasan` | Besant — `paśyanśṛṇvanspṛśañjighrannaśnangacchanśvasansvapan`<br>Dataset — `paśyan śṛṇavanspṛśañjighrannaśnangacchansvapan śvasan` | GRETIL and Stotra confirm the sequence “sleeping, breathing”. The reverse order in Besant changes the sequence of participles. |
| 6.7.2 | `śītoṣṇasukhaduḥkheṣu tathā mānāpamānayoḥ` | GRETIL — `śītoṣṇasukhaduḥkheṣu tathā mānāvamānayoḥ` | IIT, Besant and Stotra read apamāna, an attested partner of māna. GRETIL uses the alternative avamāna. |
| 6.11.2 | `nātyucchritaṁ nātinīcaṁ cailājinakuśottaram` | Besant — `nātyucchritaṁ nātinīcaṁ celājinakuśottaram` | The recommended reading agrees with IIT, GRETIL, Stotra. |
| 6.24.1 | `saṅkalpaprabhavānkāmāṁstyaktvā sarvānaśeṣataḥ` | Besant — `saṅkalpaprabhāvānkāmāṁstyaktvā sarvānaśeṣataḥ` | The recommended reading agrees with IIT, GRETIL, Stotra. |
| 6.39.1 | `etanme saṁśayaṁ kṛṣṇa chettumarhasyaśeṣataḥ` | Besant — `etaṁ me saṁśayaṁ kṛṣṇa chettumarhasyaśeṣataḥ` | The recommended reading agrees with IIT, GRETIL, Stotra. |
| 7.11.1 | `balaṁ balavatāṁ cāhaṁ kāmarāgavivarjitam` | Besant — `balaṁ balavatāmasmi kāmarāgavivarjitam` | Stotra and GRETIL corroborate IIT’s coordinated clause with cāhaṁ. Besant instead inserts asmi. |
| 8.7.2 | `mayyarpitamanobuddhirmāmevaiṣyasyasaṁśayam` | GRETIL, Stotra — `mayy arpitamanobuddhir mām evaiṣyasy asaṁśayaḥ` | Gita Press p. 109 corroborates the final accusative/adverb asaṁśayam, as does Besant. GRETIL and Stotra have the nominative. |
| 8.9.1 | `kaviṁ purāṇamanuśāsitāra maṇoraṇīyāṁsamanusmaredyaḥ` | Stotra — `kaviṁ purāṇam anuśāsitāram anoraṇīyāṁsam anusmared yaḥ` | IIT and Besant have the retroflex nasal of aṇu in both the genitive and the comparative. GRETIL corroborates this. |
| 9.19.1 | `tapāmyahamahaṁ varṣaṁ nigṛhṇāmyutsṛjāmi ca` | Stotra — `tapāmyahamahaṁ varṣaṁ nigṛṇhāmyutsṛjāmi ca` | The recommended reading agrees with IIT, Besant, GRETIL. |
| 9.21.2 | `evaṁ trayīdharmamanuprapannā gatāgataṁ kāmakāmā labhante` | IIT, Dataset — `eva trayīdharmamanuprapannā gatāgataṁ kāmakāmā labhante` | Gita Press p. 123 and all independent collation witnesses support evaṁ “thus”. The dropped nasal in IIT and Dataset reads eva. |
| 11.16.1 | `anekabāhūdaravaktranetraṁ paśyāmi tvāṁ sarvato'nantarūpam` | GRETIL — `anekabāhūdaravaktranetraṁ / paśyāmi tvā sarvato 'nantarūpam` | Gita Press p. 145, Besant and Stotra confirm the expressed object tvāṁ. |
| 11.20.2 | `dṛṣṭvādbhutaṁ rūpamugraṁ tavedaṁ lokatrayaṁ pravyathitaṁ mahātman` | GRETIL — `dṛṣṭvādbhutaṁ rūpam idaṁ tavograṁ / lokatrayaṁ pravyathitaṁ mahātman` | IIT, Besant and Stotra agree on the placement of ugram and idam. The critical text switches their positions. |
| 11.21.1 | `amī hi tvāṁ surasaṅghā viśanti kecidbhītāḥ prāñjalayo gṛṇanti` | GRETIL — `amī hi tvā surasaṁghā viśanti / ke cid bhītāḥ prāñjalayo gṛṇanti` | Gita Press p. 147, Besant and Stotra corroborate tvāṁ as the object of the praise. |
| 11.22.2 | `gandharvayakṣāsurasiddhasaṅghā vīkṣante tvāṁ vismitāścaiva sarve` | GRETIL — `gandharvayakṣāsurasiddhasaṁghā / vīkṣante tvā vismitāś caiva sarve` | Gita Press p. 147, Besant and Stotra corroborate tvāṁ. GRETIL has the alternate form tvā. |
| 11.23.2 | `bahūdaraṁ bahudaṁṣṭrākarālaṁ dṛṣṭvā lokāḥ pravyathitāstathāham` | Besant — `bahūdaraṁ bahudaṁṣṭrākarālam dṛṣṭvā lokā pravyathitāstathāham` | The recommended reading agrees with IIT, GRETIL, Stotra. |
| 11.32.2 | `ṛte'pi tvāṁ na bhaviṣyanti sarve ye'vasthitāḥ pratyanīkeṣu yodhāḥ` | GRETIL — `ṛte 'pi tvā na bhaviṣyanti sarve / ye 'vasthitāḥ pratyanīkeṣu yodhāḥ` | Gita Press p. 151, Besant and Stotra support the object of ṛte ’pi, tvāṁ. |
| 11.34.2 | `mayā hatāṁstvaṁ jahi mā vyathiṣṭhā yudhyasva jetāsi raṇe sapatnān` | Besant — `mayā hatāṁstvaṁ jahi mā vyathiṣṭhāḥ yuddhyasva jetāsi raṇe sapatnān` | The recommended reading agrees with IIT, GRETIL, Stotra. |
| 11.43.2 | `na tvatsamo'styabhyadhikaḥ kuto'nyo lokatraye'pyapratimaprabhāva` | Besant — `na tvatsamo'styabhyadhikaḥ kuto'nyo lokatraye'pyapratimaprabhāvaḥ` | Gita Press p. 156, Stotra and GRETIL support the final vocative apratimaprabhāva. Besant has a nominative ending. |
| 11.54.1 | `bhaktyā tvananyayā śakya ahamevaṁvidho'rjuna` | Dataset — `bhaktyā tvananyayā śakyamahamevaṁvidho'rjuna` | Gita Press p. 160 and the independent witnesses support the regular infinitive draṣṭuṁ. IIT and Gita Press agree on śakya aham. |
| 11.54.2 | `jñātuṁ draṣṭuṁ ca tattvena praveṣṭuṁ ca parantapa` | IIT, Dataset — `jñātuṁ dṛṣṭuṁ ca tattvena praveṣṭuṁ ca parantapa` | Gita Press p. 160 and the independent witnesses support the regular infinitive draṣṭuṁ. IIT and Gita Press agree on śakya aham. |
| 12.14.2 | `mayyarpitamanobuddhiryo madbhaktaḥ sa me priyaḥ` | Besant — `mayyarpitamanobuddhiryo me bhaktaḥ sa me priyaḥ` | The recommended reading agrees with IIT, GRETIL, Stotra. |
| 12.18.1 | `samaḥ śatrau ca mitre ca tathā mānāpamānayoḥ` | Besant — `samaḥ śatrau ca mitre ca tathā mānapamānayoḥ`<br>GRETIL — `samaḥ śatrau ca mitre ca tathā mānāvamānayoḥ` | Gita Press p. 167 and Stotra confirm the māna/apamāna pair and the long ā of the compound. GRETIL has avamāna. |
| 13.17.2 | `jñānaṁ jñeyaṁ jñānagamyaṁ hṛdi sarvasya viṣṭhitam` | Besant — `jñānaṁ jñeyaṁ jñānagamyaṁ hṛdi sarvasya dhiṣṭhitam` | Gita Press p. 174, Stotra and GRETIL support viṣṭhitam, which is also the IIT reading. |
| 13.20.1 | `kāryakaraṇakartṛtve hetuḥ prakṛtirucyate` | IIT, Besant, GRETIL, Dataset — `kāryakāraṇakartṛtve hetuḥ prakṛtirucyate` | Gita Press p. 175 and Stotra read karaṇa (“instrument”). IIT, Besant and GRETIL have kāraṇa (“cause”). The reference follows the Gita Press reading. |
| 13.32.2 | `sarvatrāvasthito dehe tathātmā nopalipyate` | Besant — `sarvatrāvasthito dehe tathāmā nopalipyate` | The recommended reading agrees with IIT, GRETIL, Stotra. |
| 14.18.2 | `jaghanyaguṇavṛttisthā adho gacchanti tāmasāḥ` | GRETIL — `jaghanyaguṇavṛttasthā adho gacchanti tāmasāḥ` | The recommended reading agrees with IIT, Besant, Stotra. |
| 14.25.1 | `mānāpamānayostulyastulyo mitrāripakṣayoḥ` | GRETIL — `mānāvamānayos tulyas tulyo mitrāripakṣayoḥ` | Besant and Stotra support IIT’s apamāna. GRETIL uses avamāna. |
| 15.4.1 | `tataḥ padaṁ tatparimārgitavyam yasmingatā na nivartanti bhūyaḥ` | Dataset — `tataḥ padaṁ tatparimārgitavya yasmingatā na nivartanti bhūyaḥ` | The recommended reading agrees with IIT, Besant, GRETIL, Stotra. |
| 15.8.2 | `gṛhītvaitāni saṁyāti vāyurgandhānivāśayāt` | Besant — `gṛhitvaitāni saṁyāti vāyurgandhānivāśayāt` | The recommended reading agrees with IIT, GRETIL, Stotra. |
| 15.20.2 | `etadbuddhvā buddhimānsyātkṛtakṛtyaśca bhārata` | Besant — `etadbudhvā buddhimān syātkṛtakṛtyaśca bhārata` | The recommended reading agrees with IIT, GRETIL, Stotra. |
| 16.4.1 | `dambho darpo'bhimānaśca krodhaḥ pāruṣyameva ca` | GRETIL — `dambho darpo 'timānaś ca krodhaḥ pāruṣyam eva ca` | The recommended reading agrees with IIT, Besant, Stotra. |
| 16.9.1 | `etāṁ dṛṣṭimavaṣṭabhya naṣṭātmāno'lpabuddhayaḥ` | Besant — `etava dṛṣṭimavaṣṭabhya naṣṭātmāno'lpabuddhayaḥ` | The recommended reading agrees with IIT, GRETIL, Stotra. |
| 16.13.1 | `idamadya mayā labdhamimaṁ prāpsye manoratham` | GRETIL — `idam adya mayā labdham idaṁ prāpsye manoratham` | The recommended reading agrees with IIT, Besant, Stotra. |
| 16.20.1 | `āsurīṁ yonimāpannā mūḍhā janmani janmani` | Dataset — `asurīṁ yonimāpannā mūḍhā janmani janmani` | The recommended reading agrees with IIT, Besant, GRETIL, Stotra. |
| 17.6.1 | `karśayantaḥ śarīrasthaṁ bhūtagrāmamacetasaḥ` | IIT, Dataset — `karṣayantaḥ śarīrasthaṁ bhūtagrāmamacetasaḥ` | Gita Press p. 209, Besant, Stotra and GRETIL support karśayantaḥ (“emaciating”). |
| 17.23.1 | `oṁ tatsaditi nirdeśo brahmaṇastrividhaḥ smṛtaḥ` | Dataset — `tatsaditi nirdeśo brahmaṇastrividhaḥ smṛtaḥ` | The opening oṁ appears in IIT, Besant, Stotra and GRETIL and supplies the first member of the threefold designation. |
| 17.25.2 | `dānakriyāśca vividhāḥ kriyante mokṣakāṅkṣibhiḥ` | Dataset — `dānakriyāśca vividhāḥ kriyante mokṣakāṅkṣi` | The independently preserved agent plural mokṣakāṅkṣibhiḥ is complete. The dataset drops its suffix. |
| 18.28.1 | `ayuktaḥ prākṛtaḥ stabdhaḥ śaṭho naiṣkṛtiko'lasaḥ` | GRETIL, Stotra — `ayuktaḥ prākṛtaḥ stabdhaḥ śaṭho naikṛtiko 'lasaḥ` | Gita Press p. 226 and Besant agree with IIT’s naiṣkṛtika. Stotra and GRETIL prefer naikṛtika. |
| 18.43.2 | `dānamīśvarabhāvaśca kṣātraṁ karma svabhāvajam` | GRETIL — `dānam īśvarabhāvaś ca kṣatrakarma svabhāvajam` | Gita Press p. 232, Besant and Stotra support kṣātraṁ, the adjectival form modifying karma. GRETIL reads kṣatrakarma. |
| 18.44.1 | `kṛṣigaurakṣyavāṇijyaṁ vaiśyakarma svabhāvajam` | GRETIL — `kṛṣigorakṣyavāṇijyaṁ vaiśyakarma svabhāvajam` | Gita Press p. 232, Besant and Stotra confirm the vṛddhi form gaurakṣya. GRETIL reads gorakṣya. |
| 18.51.1 | `buddhyā viśuddhayā yukto dhṛtyātmānaṁ niyamya ca` | Besant — `buddhyā viśuddhayā yukto dhṛtyātmānaṁ niyasya ca` | The recommended reading agrees with IIT, GRETIL, Stotra. |
| 18.66.2 | `ahaṁ tvā sarvapāpebhyo mokṣayiṣyāmi mā śucaḥ` | Besant — `ahaṁ tvāṁ sarvapāpebhyo mokṣayiṣyāmi mā śucaḥ` | IIT, Stotra and GRETIL support the enclitic accusative tvā. Besant uses the full form tvāṁ. |
| 18.68.1 | `ya imaṁ paramaṁ guhyaṁ madbhakteṣvabhidhāsyati` | Besant, GRETIL, Stotra — `ya idaṁ paramaṁ guhyaṁ madbhakteṣvabhidhāsyati` | Gita Press p. 240 corroborates both imaṁ paramam and the nominative asaṁśayaḥ. Idaṁ and the adverb asaṁśayam are attested alternatives. |
| 18.68.2 | `bhaktiṁ mayi parāṁ kṛtvā māmevaiṣyatyasaṁśayaḥ` | Besant — `bhaktiṁ mayi parāṁ kṛtvā māmevaiṣyatyasaṁśayam` | Gita Press p. 240 corroborates both imaṁ paramam and the nominative asaṁśayaḥ. Idaṁ and the adverb asaṁśayam are attested alternatives. |
| 18.72.2 | `kaccidajñānasaṁmohaḥ pranaṣṭaste dhanañjaya` | Besant — `kaccidajñānasammohaḥ praṇaṣṭaste dhanañjaya` | The recommended reading agrees with IIT, GRETIL, Stotra. |
| 18.73.1 | `naṣṭo mohaḥ smṛtirlabdhā tvatprasādānmayācyuta` | Besant — `naṣṭo mohaḥ smūtirlabdhā tvatprasādānmayācyuta` | The recommended reading agrees with IIT, GRETIL, Stotra. |

## Complete line counts and non-anuṣṭubh inventory

Every entry gives the two printed-line syllable counts. Verse 0 in chapter 13 is the extra opening question.

### Chapter 1

**Non-anuṣṭubh** — none.

```text
1=16/16  2=16/16  3=16/16  4=16/16  5=16/16  6=16/16  7=16/16  8=16/16  9=16/16  10=16/16
11=16/16  12=16/16  13=16/16  14=16/16  15=16/16  16=16/16  17=16/16  18=16/16  19=16/16  20=16/16
21=16/16  22=16/16  23=16/16  24=16/16  25=16/16  26=16/16  27=16/16  28=16/16  29=16/16  30=16/16
31=16/16  32=16/16  33=16/16  34=16/16  35=16/16  36=16/16  37=16/16  38=16/16  39=16/16  40=16/16
41=16/16  42=16/16  43=16/16  44=16/16  45=16/16  46=16/16  47=16/16
```

### Chapter 2

**Non-anuṣṭubh** — 5, 6, 7, 8, 20, 22, 29, 70.

```text
1=16/16  2=16/16  3=16/16  4=16/16  5=22/22  6=24/22  7=22/22  8=22/22  9=16/16  10=16/16
11=16/16  12=16/16  13=16/16  14=16/16  15=16/16  16=16/16  17=16/16  18=16/16  19=16/16  20=22/22
21=16/16  22=22/22  23=16/16  24=16/16  25=16/16  26=16/16  27=16/16  28=16/16  29=23/22  30=16/16
31=16/16  32=16/16  33=16/16  34=16/16  35=16/16  36=16/16  37=16/16  38=16/16  39=16/16  40=16/16
41=16/16  42=16/16  43=16/16  44=16/16  45=16/16  46=16/16  47=16/16  48=16/16  49=16/16  50=16/16
51=16/16  52=16/16  53=16/16  54=16/16  55=16/16  56=16/16  57=16/16  58=16/16  59=16/16  60=16/16
61=16/16  62=16/16  63=16/16  64=16/16  65=16/16  66=16/16  67=16/16  68=16/16  69=16/16  70=22/22
71=16/16  72=16/16
```

### Chapter 3

**Non-anuṣṭubh** — none.

```text
1=16/16  2=16/16  3=16/16  4=16/16  5=16/16  6=16/16  7=16/16  8=16/16  9=16/16  10=16/16
11=16/16  12=16/16  13=16/16  14=16/16  15=16/16  16=16/16  17=16/16  18=16/16  19=16/16  20=16/16
21=16/16  22=16/16  23=16/16  24=16/16  25=16/16  26=16/16  27=16/16  28=16/16  29=16/16  30=16/16
31=16/16  32=16/16  33=16/16  34=16/16  35=16/16  36=16/16  37=16/16  38=16/16  39=16/16  40=16/16
41=16/16  42=16/16  43=16/16
```

### Chapter 4

**Non-anuṣṭubh** — none.

```text
1=16/16  2=16/16  3=16/16  4=16/16  5=16/16  6=16/16  7=16/16  8=16/16  9=16/16  10=16/16
11=16/16  12=16/16  13=16/16  14=16/16  15=16/16  16=16/16  17=16/16  18=16/16  19=16/16  20=16/16
21=16/16  22=16/16  23=16/16  24=16/16  25=16/16  26=16/16  27=16/16  28=16/16  29=16/16  30=16/16
31=16/16  32=16/16  33=16/16  34=16/16  35=16/16  36=16/16  37=16/16  38=16/16  39=16/16  40=16/16
41=16/16  42=16/16
```

### Chapter 5

**Non-anuṣṭubh** — none.

```text
1=16/16  2=16/16  3=16/16  4=16/16  5=16/16  6=16/16  7=16/16  8=16/16  9=16/16  10=16/16
11=16/16  12=16/16  13=16/16  14=16/16  15=16/16  16=16/16  17=16/16  18=16/16  19=16/16  20=16/16
21=16/16  22=16/16  23=16/16  24=16/16  25=16/16  26=16/16  27=16/16  28=16/16  29=16/16
```

### Chapter 6

**Non-anuṣṭubh** — none.

```text
1=16/16  2=16/16  3=16/16  4=16/16  5=16/16  6=16/16  7=16/16  8=16/16  9=16/16  10=16/16
11=16/16  12=16/16  13=16/16  14=16/16  15=16/16  16=16/16  17=16/16  18=16/16  19=16/16  20=16/16
21=16/16  22=16/16  23=16/16  24=16/16  25=16/16  26=16/16  27=16/16  28=16/16  29=16/16  30=16/16
31=16/16  32=16/16  33=16/16  34=16/16  35=16/16  36=16/16  37=16/16  38=16/16  39=16/16  40=16/16
41=16/16  42=16/16  43=16/16  44=16/16  45=16/16  46=16/16  47=16/16
```

### Chapter 7

**Non-anuṣṭubh** — none.

```text
1=16/16  2=16/16  3=16/16  4=16/16  5=16/16  6=16/16  7=16/16  8=16/16  9=16/16  10=16/16
11=16/16  12=16/16  13=16/16  14=16/16  15=16/16  16=16/16  17=16/16  18=16/16  19=16/16  20=16/16
21=16/16  22=16/16  23=16/16  24=16/16  25=16/16  26=16/16  27=16/16  28=16/16  29=16/16  30=16/16
```

### Chapter 8

**Non-anuṣṭubh** — 9, 10, 11, 28.

```text
1=16/16  2=16/16  3=16/16  4=16/16  5=16/16  6=16/16  7=16/16  8=16/16  9=22/22  10=22/23
11=22/22  12=16/16  13=16/16  14=16/16  15=16/16  16=16/16  17=16/16  18=16/16  19=16/16  20=16/16
21=16/16  22=16/16  23=16/16  24=16/16  25=16/16  26=16/16  27=16/16  28=22/22
```

### Chapter 9

**Non-anuṣṭubh** — 20, 21.

```text
1=16/16  2=16/16  3=16/16  4=16/16  5=16/16  6=16/16  7=16/16  8=16/16  9=16/16  10=16/16
11=16/16  12=16/16  13=16/16  14=16/16  15=16/16  16=16/16  17=16/16  18=16/16  19=16/16  20=22/22
21=22/22  22=16/16  23=16/16  24=16/16  25=16/16  26=16/16  27=16/16  28=16/16  29=16/16  30=16/16
31=16/16  32=16/16  33=16/16  34=16/16
```

### Chapter 10

**Non-anuṣṭubh** — none.

```text
1=16/16  2=16/16  3=16/16  4=16/16  5=16/16  6=16/16  7=16/16  8=16/16  9=16/16  10=16/16
11=16/16  12=16/16  13=16/16  14=16/16  15=16/16  16=16/16  17=16/16  18=16/16  19=16/16  20=16/16
21=16/16  22=16/16  23=16/16  24=16/16  25=16/16  26=16/16  27=16/16  28=16/16  29=16/16  30=16/16
31=16/16  32=16/16  33=16/16  34=16/16  35=16/16  36=16/16  37=16/16  38=16/16  39=16/16  40=16/16
41=16/16  42=16/16
```

### Chapter 11

**Non-anuṣṭubh** — 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50.

```text
1=17/16  2=16/16  3=16/16  4=16/16  5=16/16  6=16/16  7=16/16  8=16/16  9=16/16  10=16/16
11=16/16  12=16/16  13=16/16  14=16/16  15=22/22  16=22/22  17=22/22  18=22/22  19=22/22  20=22/22
21=22/22  22=22/22  23=22/22  24=22/22  25=22/22  26=22/22  27=22/22  28=22/22  29=22/22  30=22/22
31=22/22  32=22/22  33=22/22  34=22/22  35=22/22  36=22/22  37=22/22  38=22/22  39=22/22  40=22/22
41=22/22  42=22/22  43=22/22  44=22/22  45=22/22  46=22/22  47=22/22  48=22/22  49=22/22  50=22/22
51=16/16  52=16/16  53=16/16  54=16/16  55=16/16
```

### Chapter 12

**Non-anuṣṭubh** — none.

```text
1=16/16  2=16/16  3=16/16  4=16/16  5=16/16  6=16/16  7=16/16  8=16/16  9=16/16  10=16/16
11=16/16  12=16/16  13=16/16  14=16/16  15=16/16  16=16/16  17=16/16  18=16/16  19=16/16  20=16/16
```

### Chapter 13

**Non-anuṣṭubh** — none.

```text
0=16/16  1=16/16  2=16/16  3=16/16  4=16/16  5=16/16  6=16/16  7=16/16  8=16/16  9=16/16
10=16/16  11=16/16  12=16/16  13=16/16  14=16/16  15=16/16  16=16/16  17=16/16  18=16/16  19=16/16
20=16/16  21=16/16  22=16/16  23=16/16  24=16/16  25=16/16  26=16/16  27=16/16  28=16/16  29=16/16
30=16/16  31=16/16  32=16/16  33=16/16  34=16/16
```

### Chapter 14

**Non-anuṣṭubh** — none.

```text
1=16/16  2=16/16  3=16/16  4=16/16  5=16/16  6=16/16  7=16/16  8=16/16  9=16/16  10=16/16
11=16/16  12=16/16  13=16/16  14=16/16  15=16/16  16=16/16  17=16/16  18=16/16  19=16/16  20=16/16
21=16/16  22=16/16  23=16/16  24=16/16  25=16/16  26=16/16  27=16/16
```

### Chapter 15

**Non-anuṣṭubh** — 2, 3, 4, 5, 15.

```text
1=16/16  2=22/22  3=23/22  4=22/22  5=22/22  6=16/16  7=16/16  8=16/16  9=16/16  10=16/16
11=16/16  12=16/16  13=16/16  14=16/16  15=22/22  16=16/16  17=16/16  18=16/16  19=16/16  20=16/16
```

### Chapter 16

**Non-anuṣṭubh** — none.

```text
1=16/16  2=16/16  3=16/16  4=16/16  5=16/16  6=16/16  7=16/16  8=16/16  9=16/16  10=16/16
11=16/16  12=16/16  13=16/16  14=16/16  15=16/16  16=16/16  17=16/16  18=16/16  19=16/16  20=16/16
21=16/16  22=16/16  23=16/16  24=16/16
```

### Chapter 17

**Non-anuṣṭubh** — none.

```text
1=16/16  2=16/16  3=16/16  4=16/16  5=16/16  6=16/16  7=16/16  8=16/16  9=16/16  10=16/16
11=16/16  12=16/16  13=16/16  14=16/16  15=16/16  16=16/16  17=16/16  18=16/16  19=16/16  20=16/16
21=16/16  22=16/16  23=16/16  24=16/16  25=16/16  26=16/16  27=16/16  28=16/16
```

### Chapter 18

**Non-anuṣṭubh** — none.

```text
1=16/16  2=16/16  3=16/16  4=16/16  5=16/16  6=16/16  7=16/16  8=16/16  9=16/16  10=16/16
11=16/16  12=16/16  13=16/16  14=16/16  15=16/16  16=16/16  17=16/16  18=16/16  19=16/16  20=16/16
21=16/16  22=16/16  23=16/16  24=16/16  25=16/16  26=16/16  27=16/16  28=16/16  29=16/16  30=16/16
31=16/16  32=16/16  33=16/16  34=16/16  35=16/16  36=16/16  37=16/16  38=16/16  39=16/16  40=16/16
41=16/16  42=16/16  43=16/16  44=16/16  45=16/16  46=16/16  47=16/16  48=16/16  49=16/16  50=16/16
51=16/16  52=16/16  53=16/16  54=16/16  55=16/16  56=16/16  57=16/16  58=16/16  59=16/16  60=16/16
61=16/16  62=16/16  63=16/16  64=16/16  65=16/16  66=16/16  67=16/16  68=16/16  69=16/16  70=16/16
71=16/16  72=16/16  73=16/16  74=16/16  75=16/16  76=16/16  77=16/16  78=16/16
```
