The `j:divineName` tag marks **every name of the God of Israel**, so that downstream processors can treat
names alike (an exporter may set them in a distinct style, or a reader may want to know which words not to
erase). It is used for:

* the Tetragrammaton, however it is printed: `יהוה`, the double or triple yod `יְיָ`/`ייָ`/`ייי`;
* Elohim and its forms (`אֱלֹהִים`, `אֱלֹהֵינוּ`, `אֱלֹהֵי`, `אֱלֹהֶיךָ`, Aramaic `אֱלָהָא`…), El (`אֵל`, `אֵלִי`),
  Eloah (`אֱלוֹהַּ`), Adonai (`אֲדֹנָי`), Shaddai (`שַׁדַּי`), Tzevaot (`צְבָאוֹת`, as a name: after another name),
  and Yah (`יָהּ`, including the `יָהּ` of `הַלְלוּיָהּ`);
* abbreviations and substitute spellings of these (see below);
* epithets that stand for God: `הַמָּקוֹם` ("the Omnipresent"), `הַקָּדוֹשׁ בָּרוּךְ הוּא`, `רִבּוֹנוֹ שֶׁל עוֹלָם`,
  "the Holy One, blessed be He", "the Cause" and the like, and the acronyms that stand for a whole epithet
  (`הקב״ה`, `רבש״ע`, `השי״ת`); `הַשֵּׁם` where it is a name (`הַשֵּׁם יִתְבָּרֵךְ`, `יִרְצֶה הַשֵּׁם`), not "the Name" of
  `קִדּוּשׁ הַשֵּׁם`;
* the same names in English and other languages: God, Lord, LORD, the Eternal, the Almighty, Adonai
  (and its Ashkenazi spelling, Adonoy), Shaddai (Shadai), Hashem, G-d;
* in Yiddish, the Hebrew names it quotes (`רִבּוֹנוֹ שֶׁל עוֹלָם`, `ה׳`, `יְיָ`) and its own: `גאָט` (with its old
  spellings and endings: `גאָטט`, `גאָטס`, `גאָטעניו`), `באַשעפֿער`, `אייבערשטער`, `האַר` in "Lord of the
  world(s)" and "Lord over all lords", and `ג-ט` (type `circumlocution`); in romanized Yiddish, Got (Gott),
  Gotenyu, Eybershter and Bashefer. Not `אַ גאָט` or `קײן גאָט` ("a god", "no god"; but `אָ גאָט`, "O God", is
  marked), nor the `גאָט` of `גאָט־פֿאָרכטיק`.

It is **not** used for:

* pronouns referring to God ("He", "His", "Thou", "They"), even when the source capitalizes them;
* other gods (`אֱלֹהִים אֲחֵרִים`, `אֱלֹהֵי הָעַמִּים`, `אֵל זָר`, "gods"), or `אֱלֹהִים` meaning human judges,
  angels, or a human (Moses "as God" to Pharaoh, Exodus 7:1);
* `אֵל` meaning power (`לְאֵל יָדִי`), the demonstrative "these" (`הֶעָרִים הָאֵל`), or a superlative where no
  reading takes it as God (`הַרְרֵי־אֵל`, "mighty mountains");
* words that only look like names: the preposition `אֶל`, `אֲדֹנִי` ("my master", as against `אֲדֹנָי`),
  `צְבָאוֹת` meaning hosts or armies, `הַמָּקוֹם` meaning "the place";
* names in document titles (`tei:title`);
* a letter of an acronym, such as the `י` of `בא״י` (`בָּרוּךְ אַתָּה יְיָ`). When the acronym is encoded as a
  `tei:choice`, the name is marked in its `tei:expan`. A name written out in full inside an abbreviated passage
  (`<tei:abbr>(O Lord, &c.)</tei:abbr>`) is still marked;
* part of a word: never `וְ<j:divineName>יַי</j:divineName>ִן` ("and wine"), nor the "God" of "God-fearing".

A prefix letter stays **outside** the element, and the element holds the name with its suffixes. Prefixes are
the same whether or not the text is pointed: `ליי`, `ביי`, `לַייָ`.

```xml
לַ<j:divineName>יְיָ</j:divineName> וֵ<j:divineName>אלֹהֵינוּ</j:divineName> הַלְלוּ<j:divineName>יָהּ</j:divineName>
```

An acronym that stands for a whole epithet is marked whole, also inside `tei:abbr`, with its prefix outside:

```xml
שֶׁ<j:divineName>הקב״ה</j:divineName>
<tei:choice><tei:abbr><j:divineName>הקב״ה</j:divineName></tei:abbr><tei:expan><j:divineName>הַקָּדוֹשׁ בָּרוּךְ הוּא</j:divineName></tei:expan></tei:choice>
```

A spelling that changes the name to avoid writing it — kuf for heh (`אֱלֹקִים`, `אֱלֹקֵינוּ`), a hyphen inside
the name (`אֱ-לֹהֵינוּ`, `שַׁ-דַּי`), `ה׳` or `ד׳`, "G-d", Hashem — is a **circumlocution**, marked with
`type="circumlocution"`. A mark with no `@type` is the name as written; the double-yod `יְיָ` is the standard
printed form of the Tetragrammaton and takes no `@type`.

```xml
<j:divineName type="circumlocution">אֱלֹקֵינוּ</j:divineName>
```

Whether such a word is a name is decided by the edition. A translated edition decides by its own translation:
where Birnbaum renders `אֵין כָּמוֹךָ בָאֱלֹהִים` (Psalms 86:8) "There is no God like thee", the word is a name in
Birnbaum, and where every translated edition renders `הַרְרֵי אֵל` "mighty mountains", it is not. An edition of
Scripture has no reading of its own, so a word that is a name on one traditional reading of its verse and not on
another is marked there with `type="interpretation"`: `קֹלֹת אֱלֹהִים` (Exodus 9:28) is thunder from before God for Onkelos and "mighty
thunderings" for JPS; `אֱלֹהִים לֹא תְקַלֵּל` (Exodus 22:27) is judges for Onkelos and Rashi, and God for the
Talmud. The decisions for single verses of the Tanakh are listed, with their reasons, in
`opensiddur/importer/util/divine_names_verses.yaml`. The Tanakh importers apply them to the text inside each verse's
`bible:` milestone and to the notes on it; liturgy that quotes a verse follows its own translation instead.

```xml
קֹלֹת <j:divineName type="interpretation">אֱלֹהִים</j:divineName>
```

`ה׳` and `ד׳` are also the numbers 5 and 4. The letters cannot tell them apart, so whoever writes the text
decides: an importer or encoder that writes a number with letters encodes it as a number, and a bare `ה׳`
or `ד׳` is the name. The marker never marks inside `tei:num`. Its lists of words that come before or after
a number (`ד׳ כוסות`, `ה׳ חומשי תורה`) are only a fallback for text that has not been decided yet.

```xml
<tei:num value="4">ד׳</tei:num> כּוֹסוֹת
בָּרוּךְ <j:divineName type="circumlocution">ה׳</j:divineName>
```
