# Bounded composition ownership review

Current processor commit: `d5c5767`. Current committed project XML was read through Git objects; exact project commit and per-file SHA256 are bound in the inventories. This is a read-only semantic review. No source reading, pointing, order, option or annotation has been changed.

## Decisions

| Existing poem identity | Recommended shared prayer identity | Ownership decision |
|---|---|---|
| `poem:uvekhen_yitqaddesh` | `prayer:amidah/uvekhen_yitqaddesh` | A genuine prose sanctification paragraph of the Amidah/Qedushah conclusion. Do not force it below the narrower incipit `ki_maqdishekha` on the evidence of one old reference scope. |
| `poem:beein_melitz` | `prayer:amidah/beein_melitz` | A complete movable pleading paragraph of that conclusion, independently addressed at differing positions. It is not established as a literary child of `od_yizkor_lanu`. |
| `poem:or_olam_beotzar_chayyim` | `prayer:or_olam_beotzar_chayyim` | Preserve its independent identity/root while changing genre. It is a complete prose praise formula reused before different Yotzer poems. A specific parent poem or an owned part of the prose Yotzer text has not been established. Placement inside a blessing is insufficient proof. |

These are new shared canonical **identities**, not document anchors or edition-row keys. The proposed three target URNs are absent from the current registry; existing `prayer:amidah` and `prayer:yotzer_or` roots exist. No alias is proposed. Final registration and three-repository reference migration remain implementation work.

## Exact existing scope evidence

Both RH day-one `musaf_qedushah_conclusion_parts.xml` witnesses have an actual `prayer:amidah/ki_maqdishekha` same-unit range containing:

1. `כי מקדישיך ... נאה לקדוש פאר מקדושים`;
2. the complete `ובכן יתקדש ... ועל מכונך והיכלך` paragraph;

until the next same-unit `prayer:amidah/od_yizkor_lanu` milestone. Its Od range then contains `עוד יזכר לנו ... כי קדוש היום לאדונינו`, **followed by** the complete `באין מליץ ... המלך המשפט` paragraph. The attached inventory records exact bytes, start lines, text/tail range and following boundary in Hebrew and English. Its text projections retain all XML choice branches and therefore are scope evidence, not a normalized recitation string.

Current daytime `ki_maqdishekha.xml` advertises the same existing parent URN for **only** the first opening paragraph, and `od_yizkor_lanu.xml` similarly advertises only Od's opening. Their full short bodies were read in both languages. Uvekhen and Beein have separate complete providers.

The actual current daytime Shacharit spine has **Ki → Beein → Od → Uvekhen**, with none of these four calls under an active conditional. The actual Minchah and Neʿilah source bodies likewise contain Ki → Beein → Od, and a separate Uvekhen body follows in the service. The Musaf Ki source instead directly contains Ki → Uvekhen. These are not simply duplicated names at different service locations: the same complete paragraph boundaries occur in different compositional orders and groupings.

Consequently the earlier review's inference “inside one old Ki/Od milestone, therefore composition-owned by that incipit” was too strong. That milestone is a coarser reference grouping; it does not by itself prove a whole-work literary hierarchy. This report supersedes that **ownership inference**, not its accurately observed RH range or accepted source words. A broad common Amidah part parent is supportable from the complete sanctification/pleading text and all actual providers; the narrower Ki/Od ownership is not needed to express either order.

## Smallest scope/spine repair

Keep existing `prayer:amidah/ki_maqdishekha` for its opening paragraph and existing `prayer:amidah/od_yizkor_lanu` for its opening paragraph, matching the current daytime complete providers. In both RH day-one providers add a same-unit `prayer:amidah/uvekhen_yitqaddesh` marker at the Uvekhen boundary, and a same-unit `prayer:amidah/beein_melitz` marker at the Beein boundary. This deliberately narrows the formerly coarse Ki/Od reference ranges; record that scope correction in the registry/review evidence. Explicitly stop the final new part before unrelated material/end of the logical prayer part.

The RH day-one spine that formerly called the broad Ki and Od ranges must now call **Ki → Uvekhen → Od → Beein** exactly once. Current daytime Shacharit/Minchah/Neʿilah keeps **Ki → Beein → Od → Uvekhen**; Musaf keeps its actually printed order. Do not replace a short current occurrence with a whole old parent call: that either inserts misplaced words or repeats an already recited paragraph. Existing structural row IDs and witness qualifiers stay structural; literal providers receive the shared canonical prayer correspondences. Per-printing wording, pages, notes and conditions remain unchanged.

A different viable design could retain the old broad Ki/Od identities as explicit composites and add new opening children, but that adds unnecessary new identities and wrapper choreography, and still does not prove the narrower authorial ownership. It is not the recommended minimal correction.

## Or Olam control evidence

All three Heidenheim–Marmorstein volume pairs have a complete short provider:

`אור עולם באוצר חיים אורות מאפל אמר ויהי`

with the same complete English sentence (“Light of the world in the treasury of life, lights from the darkness did He call forth and it came to pass”). The different holiday poems follow it as separate transclusions. In RH day one the next poem is Melekh Azur Gevurah; in day two it is Melekh Amon; then the Hameir part resumes. The YK daytime call is likewise separate. The day-two Shuvah-specific opening is a separately attested wording of this same formula and must keep its exact witness points when migrated.

The actual complete generic `prayer:yotzer_or` Hebrew provider was read and contains the blessing from `ברוך אתה ... יוצר אור` through `ברוך אתה ... יוצר המאורות`; this Or Olam formula is absent. The complete distinct Shuvah poem, with its own attribution/acrostic and refrain structure, starts **`אור עולם קראו`**, not **`אור עולם באוצר חיים`**. Similar opening words and service proximity do not make the formula a fragment of that poem.

Thus a Yotzer child remains a possible future editorial/compositional decision, but present evidence proves reuse of a self-contained prose formula rather than ownership by one existing parent. The conservative correction is `prayer:or_olam_beotzar_chayyim`, retaining current scope and independent root, and replacing its references everywhere without rewriting the surrounding blessing or inventing a full Yotzer provider that includes it for every rite.

## Required implementation proof

Use the shared factoring pipeline, not document-anchor transclusions. Register the three shared targets, migrate all actual providers/callers/source recipes and names coherently, and prove unique canonical providers per witness. Compile actual shared milestone ranges through an isolated reference database in both languages. Compare before/after full recitation branches and page-to-word positions: old broad RH Ki equals new Ki+Uvekhen, old broad RH Od equals new Od+Beein; current YK orders remain unchanged. Check every intrinsic option, note target and source quotation. The attached successful inventory is scoped to current Git content; two requested English Neʿilah filenames were absent and no English text was reconstructed from Hebrew.
