# Preliminary independent source structure and identity review: scans 660–703

Status: image-only initial survey and existing-provider search, not a source transcription, final encoding review, or batch acceptance. No primary or blind transcription was consulted. Contact sheets were viewed first; individual original images were then viewed, including every page 682–703. Prior scan 658 was opened only afterward to read its regional-order direction. All image views and hashes are listed in manifest.json.

## Physical scope and service boundaries

- 660–667: Neʿilah supplications, printed347–350, Hebrew on even scans and facing English on odd scans.
- 668–675: printed351–358, eight consecutive Hebrew pages. These are **not** untranslated gaps to fill from other occurrences. English directions on some of them remain directions within the Hebrew witness.
- 676–681: printed359–361, Hebrew/English pairs. Avinu Malkenu then Kaddish and concluding declaration of unity complete Neʿilah.
- **682 starts a new service, מעריב למוצאי יום כפור**, printed362. It must not remain a child of Neʿilah. 682–694, printed362–374, are Hebrew-only Maariv for the conclusion of Yom Kippur, with some bilingual explanatory directions.
- **695–696 are Birkat Levanah**, printed375–376, Hebrew-only, a separate named appendix/service rather than an extension of the weekday Amidah.
- **697 is the Kaddish appendix**, printed377, Hebrew/Aramaic, with an English direction for the rabbinic insertion.
- **698–703 are the memorial-service appendix**, printed378–380: Hebrew698/700/702 and English699/701/703. It has its own body heading סדר הזכרת נשמות at698. The English martyrs paragraph starts699 and continues701; the Hebrew martyrs paragraph starts698 and continues700. Av Harachamim starts700/701 and concludes702/703.
- **No page in660–703 is blank.** Contact sheets692 and700 were created before all later source images were available: their gray empty slots are absent previews, not evidence of blank source leaves. Original695–703 all contain text. Final703 is short but contains the last translated Av Harachamim verses.

## Neʿilah supplication units, 660–667

660/661 prints a series of short, complete selections from longer works. Do not call each selection a whole-work witness merely because it is the only stanza printed here.

1. במוצאי מנוחה קדמנוך תחלה: only the opening stanza of the known poem. The small Metz rubric precedes this stanza and therefore controls this stanza, **not every following supplication**. It says Metz does not say this חרוז. Existing whole identity `poem:bemotzaei_menuchah`; inspect its established `/1` extent in Metsudah before selecting. It is not `bemotzaei_yom_menuchah`, a different poem.
2. יי יי אל רחום וחנון ... ונקה; וסלחת לעוננו ולחטאתנו ונחלתנו: printed independently after Bemotzaei. Exodus34:6–7 partial (ends at ונקה, not the remainder of v7) followed by34:9 partial; exclude unprinted introduction `אל מלך יושב` here.
3. מלאכי רחמים משרתי עליון ... אולי ירחם: first stanza only, existing `poem:malakhei_rachamim_meshartei_elyon` (Metsudah has the longer complete poem and registered stanza subunits).
4. ישראל נושע ביי תשועת עולמים גם היום יושע ...: poem refrain/selection, **not** simply the full Isaiah45:17 witness. Existing `poem:yisrael_nosha` has the poetic refrain; `prayer:yisrael_nosha_badonai` instead opens with the biblical verse and follows with different petition verses. Compare complete extents, do not choose by incipit alone.
5. Repeat direction `אל מלך יושב ... עד ויקרא בשם ה׳` follows the Israel stanza, then רועה ישראל האזינה ... מי יקום יעקב כי קטן הוא. This is a coherent assembled petition; first clause citesPsalm80:2, final one adaptsAmos7:2. No existing matching complete provider found in the targeted Birnbaum/Metsudah/previous Marmorstein search; do not mint a whole identity until broader registry/alias/project search closes.
6. חננו יי חננו עננו יי עננו עזרנו אלהי ישענו כי עליך נשענו. Existing `poem:chonnenu_adonai_chonnenu` first refrain is a likely match, but check its exact first-unit extent. Psalm123:3a is only the first clause, not all the liturgical text.

662/663:
7. אדני שמעה אדני סלחה ... כי שמך נקרא על עירך ועל עמך: Daniel9:19, exact printed verse extent. Registry also contains `poem:adonai_shemaah_adonai_selachah`; distinguish longer poem from this printed verse. Prefer Bible verse identity for the exact verse rather than inventing another identity.
8. לך אדני הצדקה ולנו בשת הפנים ... נא לנו אל תפשת: existing `prayer:lekha_adonai_hatzedaqah` is a candidate, but the longer Metsudah prayer must be compared for extent. Do not let reused root transclude more than the printed selection.
9. Repeat direction to El Melekh before אם עונינו ענו בנו ... אל באפך פן תמעיטנו. This is first stanza of `poem:im_avoneinu_anu_vanu`, whose Metsudah provider contains the full later stanzas. `prayer:im_avoneinu_anu` is a different verse-chain, not this stanza.
10. אדני האדונים ... אל תזכר לנו עונות ראשונים: opening stanza of `poem:adonei_haadonim_hashqifah` (one minor opening noun variant is not a different canonical work).
11. אנקת מסלדיך תעל ... שומע תפלת באי עדיך: opening stanza of `poem:enqat_mesalledekha_taal`.

664/665:
12. מי אל כמוך נשא עון ... כי חפץ חסד הוא: Micah7:18. Metz explicitly omits **this verse**, with its local instruction immediately above. Do not extend to the following Ki Hineh.
13. כי הנה כחמר ביד היוצר ... לברית הבט ואל תפן ליצר: first stanza of the full poem. Registry contains existing `poem:ki_hineh_kachomer` and imported duplicate `_64454`; compare the actual existing providers and select the canonical established identity, not a fresh name. Preserve the spelling of this printing.
14. Parenthesized המבדיל בין קדש לחול חטאתינו ימחול כספנו וזרענו ירבה כחול וככוכבים בלילה: explicitly **למוצאי שבת**, so include only when Yom Kippur ends on Saturday night, using `motzaei-shabbat` rather than assuming the current Jewish day's `shabbat`. This is the first stanza/refrain of `poem:hamavdil_bein_qodesh_lechol`; it is **not** the Havdalah blessing `prayer:hamavdil_bein_qodesh_lechol`.
15. יזכר לנו ברית אבות כאשר אמרת introduces Leviticus26:42; bound the quote separately from the preface.
16. Attribution before זכור ברית אברהם ועקדת יצחק. The poem has repeated printed congregational refrain. Opening following stanza begins at664 foot and continues666 top; **do not break at scan boundary**. 666 then prints גולה אחר גולה, a later stanza of the same known Zechor Berit poem, followed by its refrain. Existing `poem:zekhor_berit_avraham`, stanza family1–8; Metsudah complete provider includes גולה אחר גולה. Need compare the first selected stanza by image, since it can differ from Metsudah's opening אשמתנו כי רבה. Do not invent a separate poem for the page continuation.

### Regional order from scan658, read after independent survey

The explicit Swabia/Switzerland list is:
במוצאי, אדני שמעה, לך אדני הצדקה, חנני יי, כי הנה כחמר, רועה ישראל, מלאכי רחמים, ישראל נושע, אם עונינו, אנקת מסלדיך, אדני האדונים, יי יי, המבדיל.

Retain this literal direction documentary. An expanded regional sequence must select these same source units in this order, without duplicating the YHWH cycle or importing unprinted full stanzas. The list does not mention every transitional Bible verse/covenant preface; its silence alone is not confident evidence to delete those in an expanded route. The original direction ends המבדיל, while the source664 makes that passage Saturday-night-only; preserve that local condition inside the regional order. Existing settings use a rite/community feature; new region values should be added only after checking the current registry. No fixed arithmetic printed-page jump.

## Covenant, confession and Amidah close,668–675

- 668 top: וזכר לנו ברית ראשונים ... ואך גם זאת...; quotedLeviticus26:45 then26:44 (source order, not biblical order).
- Two columns beginning668 are **continuous alternative rite tracks**. Right/default starts רחם עלינו ואל תשחיתנו; left/Frankfurt has the Hebrew-script German region direction then קבץ נדחינו. Both continue669. Each must be read top-to-bottom within its track, not across the rows, and kept coherent through the page change. They rejoin at full-width אמרינו האזינה ... כי לך יי הוחלנו אתה תענה אדני אלהינו at669 foot. Distinct page-specific variants do not create new canonical identities; use existing verse/prayer identities with edition-local occurrence contexts.
- 670 common אלהינו ואלהי אבותינו אל תעזבנו ... וסלחת לעוננו כי רב הוא; alternative `כי תכפר` is signed textual apparatus, not an independent optional recitation. Then מחל וסלח לעונותינו ביום (השבת הזה וביום) הכפרים הזה ...; marked Shabbat words are internal conditions.
- Lower670 repeats a two-column selection: default מה העבר פשעינו ... until ומול את לבבנו ...; Frankfurt and some other communities use שאנו עזי פנים ... and its following penitential continuation. Both meet at the final full-width ומול את לבבנו... words and then סלח לנו מחל לנו כפר לנו. Do not recite the common ומול twice.
- 671 printed חזן/קהל table is alternating call and response: כי אנו עמך ואתה אלהינו / אנו בניך ואתה אבינו etc. Keep two performance parts per row, source speaker labels in local description notes; no spoken-role `@ana`.
- Small Frankfurt instruction after the table sends directly to אנא תבא לפניך, thus omitting the following regular אנו עזי פנים paragraph at this occurrence; it does not skip Ashamnu. Following shared viduy spans671 foot,672,673: Ashamnu/Sarnu/MahNomar then Neʿilah-specific אתה נותן יד and אתה הבדלת.
- 672's **אתה נותן יד/אתה הבדלת are the same canonical prayer extent as the earlier Neʿilah silent printing**, not a new text because it occurs in repetition. Preserve this printing's exact words and its untranslated status.
- 673 top continues prayer and Bible quotes; explicit signed alternative `(נ״א אתה)` belongs in apparatus. Shabbat insertions embedded in central blessing remain conditional. רצה at673 foot starts Avodah; footer `סדר דוכן as on page254` is a navigation instruction to the existing priestly-blessing section, not recited words. Correct logical place of full referenced sequence must be determined from the Amidah context (not appended after all of Retzeh's printed words merely because footer is at page end).
- 674 begins ותחזינה then Modim. Marginal/left Modim deRabbanan is the congregation's simultaneous alternate utterance to cantor's main Modim; it is not a paragraph to insert into the cantor's literal stream. Continue with ועלכלם, וחתום לחיים, וכלהחיים, birkatKohanim fullNumbers6:24–26 with intro, then SimShalom.
- 675: continuation BeseferChayim then printed Bible verses and hayatametzenu call-response list. Instructions explicitly openArk for Hayom and closeArk before the following ביום הזה תביאנו... versechain. This Ark movement must survive condition choices. Text ends at blessing עושה השלום, before the distinct AvinuMalkenuopening676.

## Avinu Malkenu, Kaddish and unity680–681

- AvinuMalkenu begins676 withArkopening and continues678; odd scans677/679 are the translation. Text on676 uses **חתמנו**, not the RoshHashanah כתבנו. Reuse `prayer:avinu_malkenu` and existing petition identities, with local setting for sealing words. The list has edition-specific order/extra lines, so do not substitute an existing whole arrangement blindly.
- Ark closes678 after complete חננו ועננו; then ועתה יגדל נא ... זכר רחמיך supplies two verses before fullKaddish. Full Kaddish starts678 foot and continues680 top (679/681 translation).
- Kaddish on680 contains congregational side responses printed withק׳ captions. Preserve each actual performance turn and avoid repeatedly adding role labels to every extracted clause.
- New **יחוד השם** body heading starts680 belowKaddish; belongs within Neʿilah conclusion.
- The initial instruction requires nightfall and openArk. Regular sequence: cantorShema once, congregation repeatsShema; ברוךשם three times (cantor+congregation); יי הוא האלהים seven times (cantor+congregation). Then closeArk and one long shofarTekiʿah. In expanded recitation, repeat transclusions at exactly these repetitions, with distinct occurrence identities.
- Frankfurt footer is a **complete alternative sequence**, not extra material after regularsequence: יי הוא האלהים seven times first, thenShema aloud once byreader+congregation, thenברוךשם softly once. Avoid printing both sequences when Frankfurt is selected. Preserve source's soft/loud and sharedspeaker instructions. Nightfallcondition doesn't replaceArk/shofarritualdirections.
- CanonicalShema identity `prayer:shema/shema_yisrael` alongsideBibleDeut6:4; ברוךשם `prayer:shema/barukh_shem`. יי הוא האלהים corresponds to the shortBible1Kings18:39 refrain; use bounded halfverse/phrase or existing prayer identity rather than claiming the fullverse twice.

## Maariv682–694

- New own structural service root/call afterNeʿilah. 682 starts eveningpreludePs78:38+20:10 thenBar'khuwithreader/congregationGermanlabels, then `prayer:maariv_aravim` (verify current registry exact spelling) and `prayer:ahavat_olam_arvit`.
- Shema683–684: Deut6:4–9 then11:13–21 thenNumbers15:37–41. Sourceprints biblicalchapters/verses; bothmilestonelevelsneeded, no inventedvisibleverse numerals. ElMelekhNeʿeman is individual-only condition, not prayerbody metadata. Instructionafterאנייי אלהיכם says join אלהיכם toאמת; preserve as localinstruction.
- אמתואמונה starts684 andcontinues685; exact samecanonical`prayer:emet_veemunah` familyasprior eveningvolumes. MiKhamokhaEx15:11, YHWHyimlokhEx15:18,PadahJer31:10.
- Hashkivenu685 fullregularweekdayseal שומר עמו ישראל לעד. Then biblicalBarukhAdonai chain685–686andיראו עינינו blessing; registry root`prayer:barukh_adonai_leolam` exists. Birnbaum carries muchofthis inlegacy`siddur:chol/arvit/barukh_adonai`; searchthecanonicalrootproviderstoavoidduplicatenewidentity.
- HalfKaddish is **only a direction** at686 afterhammelekh; do notinventprintedtextthere. AmidahAdonaiSefatai follows.
- WeekdayAmidah686–690: Avot/Geʿvurot/KedushatHashem, Binahincluding**AttahChonantanu**, Teshuvah/Selichah/Geulah/Refuah/BirkatHashanim/QibbutzGaluyot/Mishpat/Velamalshinim/Tzaddiqim/Yerushalayim/TzemachDavid/ShemaQolenu/Retzeh/Modim/**ShalomRav**/ElohaiNetzor. PostYK weekdayprints ordinary האל הקדוש andordinaryMishpatseal, nohighholidayinsertions. Reuseexisting`prayer:amidah/*`;do notcopysilentYKspecialwords.
- End690 literalinstruction `קדיש שלם, עלינו, קדיש יתום` orders textselsewhere; preserve documentary references and expanded canonicalcalls. 691's instruction explicitlyplaces thefollowingSaturdaynightchain **beforeAleinu**; reconstructexpandedorderasfullKaddish→conditionalVeyittenLekha→Aleinu→mournersKaddish, notcopyphysicalappend691aftertheentireclosingdirective.
- **691–693 top is VeyittenLekha, NOT Psalm91/VayehiNoam.** 691startsGen27:28 ויתןלך האלהים andruns aBibleblessingcollage through693top. Parentcontactsheetlook couldmisidentify. ActualBiblepassages matchBirnbaum`motzaei_shabbat_veyitten_lekha.xml`. ConditionalSaturdaynight only. Psalm128printedcomplete693middlebelongsinthisconditionalchain, andchainends**beforeAleinu**.
- Aleinu begins693bottomandends694top;BiblequotationfromוידעתהיוםDeut4:39 thenEx15:18andZech14:9intheconclusion. Preserveeditionsmalltextandcanonidentities.
- Final694bilingualhalakhicdirections are sourceinstructions: Havdalahwine;spicesonlyYKendedShabbat withlocalvariationexplicit;lightmusthaveburnedonYKorelsebelitfromit, newlykindledonlyafterShabbat;greetings,returnhome,meal,Sukkahpreparation,blessingNewMoon. **Havdalah's actual blessings are not printed here.** Documentaryshouldnotmanufacturethem.

## Appendices695–703

BirkatLevanah695–696:
- WholePsalm148is**not**printed:695opensonlyPs148:1–6thengoesPs8:4–5. Preserveexactcoherentexcerptboundaries,not148whole.
- Blessingאשרבמאמרובראשחקיםthroughמחדשחדשים,thenברוךיוצרך/עושך/קונך/בוראך eachtobesaidthreetimeslabelג״פ. Danceinstructiondoesn'trequireactualjumping(printedparentheticalclarification). KeshemShe'aniRoqedandTippolforward/backwardthreefold. DavidMelekhYisrael,ShalomAleikhemresponseboththreefold,SimmanTovthreefold. TheseareindependentlyrepeatableunitsthatcanreuseexistingBirnbaumcanonicallegacyidentities;donotmintnewonesjusttoreclassifyasprayer.
- 696KolDodiSong2:8–9,BaraitaSanhedrin42a,MiZotSong8:5partial,YehiRatzonforfullmoon(followedGenesis1:16partial,Hosea3:5partial),Psalm121full,Psalm150full.
- FinaldirectiontoPsalm67andmournersKaddishprintsincipitonlyandordersresponsetoKaddish. Preserveasnavigation/incipit,dontclaimfullPsalm67printed.
- ExistingBirnbaum`birkat_halevanah.xml`hasword-bearinglegacy`siddur:berakhot/birkat_halevanah/*`providers. Recordthelegacyidentityratherthanmintingcompetingprayerrootswithoutacoordinatedrename.

Kaddish697:
- CompleteindependentlyprintedstandardKaddishwithoutTitqabbal,followedseparatedrabbananinsertion. The sourceasteriskis**in-place substitution/insertion typography**,notrecitedasteriskandnotanindependentappendafterOsehShalom. Useralreadyrequiredinternalconditionalsthisexactfeatureinothervolumes. Reuseshared`kaddish/*`unitsandgatesderabbananinsertionafterYitbarakh/beforeYeheShlama. Theclosingcueexplicitly`יהאשלמארבא וכו׳`referstocommoncontinuation.
- Additions`עליכון`and`וארעא`areparenthesizedoptionaltext,notnewbrancheswithduplicatedentireKaddish. Priorvolumepatternshouldguide.

Yizkor698–703:
- Fourpersonalprayers:father,mother,allrelatives,andmartyrs. Sourcehasrelatives**pluralgroup**,notmerelyfather+mothervariant. Firsttwoexisting`prayer:yizkor/father`,`.../mother`;fourthexisting`.../martyrs`;thirdrequiresfullregistry/corpussearchforactualmatchingpluralrelativeformbeforeanynewsubidentity. Generic`prayer:yizkor_elohim_et`is**NOT memorialYizkor**:itsMetsudahproviderbeginsויצכוראלהיםאתבריתוandquotescovenantGenesis;rejectthathomonymousroot.
- 698topregionalrubriccreditsPolandcustomforthememorialplacementafterHaftarah/directions;do notputthisappendixmechanicallyafterMoonblessinginexpandedShacharit. Documentnamedappendixwithservice'sexistingreferenceandsourcecredits.
- 700/701aftermartyrsparagraph:scripturalmortalitychainPs144:3–4,Ps90:6and90:3,Deut32:29,Ps49:18,Ps37:37,Ps34:23(inHebrewversification). TheninstructioncantorPsalm130andmemorialholycommunitiesbeforeAvHarachamim.
- AvHarachamimcanonical`prayer:av_harachamim/shokhen_meromim`andpartfamilyexists,withBirnbaumprovider;genericotherroot`av_harachamim/hu_yerachem`isarkprayerandnotthiswork. Preservecontinuouspoem/prayer700–702and701–703. Signedhistoricalcontextnotacritictoomitviolentretributionwords.
- QuotesAvHarachamim:Deut32:43,Joel4:21(Hebrewnumbering),Ps79:10,Ps9:13,Ps110:6–7. EverywholeverseandchapteridentitycanreuseBiblecanonicalURNs,withboundedliteraloccurrenceswhenrepeatconflictsarise.

## Identity search artifacts and limitations

- `existing_provider_matches.json`: normalized-spellingfirstpasswithpathsandSHA256,matchingroot-levelsourceprovidersinBirnbaum,MetsudahSelichot,MetsudahweekdayandallavailableMarmorsteinvolumes(includingcurrentstandaloneproject).
- `shorter_incipit_provider_matches.json`: secondpassstripsphysicalspaces/maqaf/punctuationtofindshorterincipitsandmaterlectionisdifferences.
- `registry_roots_shortlist.json`, `specific_registry_families.json`: actualcurrentregistryrecords,read-only.
- Noaliasesornameschanged,noregistryentryadded,noencodingcodechanged.
- Completesourcepointing,paratextwording,uncertainlettersandacrosticmarkingstillrequirethefullpagereadersanddedicatedquestions. Thisscopeplanmustnotbeusedasasecondtranscriptionorfinalapproval.
