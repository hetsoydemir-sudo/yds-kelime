# Cümle içi modu — cümle yazım rehberi

Bu rehber, YDS Kelime Defteri uygulamasının **Cümle içi** modu için cümle yazan ve denetleyen ajanlar içindir.

## Kim için, ne için

- Okuyucu bir üniversite mezunu, İngilizcesi **A2–B1**. YÖKDİL (alanı **Sosyal Bilimler**) ve YDS'ye hazırlanıyor.
- Cümle içi modunda her kartın **iki cümlesi** var:
  1. **Öğretme cümlesi (`o`)**: kelimeyle ilk tanışmada önce bu cümle görünür. Okuyucu anlamı bağlamdan tahmin etmeye çalışır,
     dokununca Türkçe çeviri açılır. Kelime ve Türkçe karşılığı aynı renkle işaretlenir.
  2. **Soru cümlesi (`s`)**: kelime oturunca YDS biçiminde sorulur. Cümlede bir boşluk (`----`) ve beş şık bulunur.
     Cevaptan sonra cümlenin çevirisi ve (varsa) kısa not gösterilir.
- Her kartın girdisi `veri/cumle_kartlari.json` biçimindedir. Alanlar:
  - `en`, `anlam` (ana Türkçe anlam), `diger_anlamlar`
  - `tur`, `t` (tablo), `islev` / `yapi` (bağlaçlarda), `bosluk` (`kok` + `parca`), `diger_dogrular`, `yakin_anlamlilar`
  - `bicim` (`kelime` | `parca`), `aday` ya da `aday_parca` (çeldirici adayları)

## Çıktı biçimi

Her parti bir JSON dizisidir: kart başına bir nesne, girdideki sırayla.

```json
{
  "id": "2|allocate|",
  "o": {
    "en": "The school {allocated} more money to its library this year.",
    "tr": "Okul bu yıl kütüphanesine daha fazla para {ayırdı}.",
    "konu": "eğitim"
  },
  "s": {
    "en": "Following a national review of rural education, which found that many village schools lacked basic equipment, the ministry ---- a larger share of its annual budget to teacher training and school libraries.",
    "a": "allocated",
    "d": [
      [
        "justified",
        "2|justify|"
      ],
      [
        "delayed",
        "2|delay|"
      ],
      [
        "froze",
        "2|freeze|"
      ],
      [
        "originated",
        "2|originate|"
      ]
    ],
    "tr": "Pek çok köy okulunda temel donanımın eksik olduğunu ortaya koyan, kırsal eğitimle ilgili ulusal bir incelemenin ardından bakanlık, yıllık bütçesinin daha büyük bir kısmını öğretmen yetiştirmeye ve okul kütüphanelerine {ayırdı}.",
    "konu": "ekonomi"
  },
  "not": ""
}
```

- `{…}` işaretli parça. İngilizcede kartın sözcükleridir, Türkçede onların karşılığı. Kesintili olabilir: `{took} these factors {into account}`.
  Her cümlede en çok 3 işaretli parça olur.
- `s.en` içinde işaret yoktur; boşluk tam olarak `----` (dört tire) ile yazılır. `s.a` boşluğa giren metindir.
- `s.d` dört çeldiricidir: `[cümledeki biçim, aday kimliği]`. Parça biçiminde kimlik yerine `null` yazılır.
- `s.tr` boşluk doldurulmuş cümlenin çevirisidir; cevabın karşılığı `{…}` ile işaretlenir.
- `konu` tek kelimedir (aşağıdaki listeden). `not` gerekmiyorsa `""` olur.

## Anlam

- Cümle, kartın **`anlam`** alanındaki anlamda kullanılır. Aynı kelimenin ayrı kartları ayrı anlamlarındadır;
  örneğin `as|neden` ile `as|zaman`, `while|karşıtlık` ile `while|zaman`. Kimlikteki ve `islev`deki anlam esastır.
- İki cümle de aynı ana anlamı kullanır. Kartın sözcüğü her cümlede **tam bir kez** geçer.

## Öğretme cümlesi (`o`)

- 6–16 kelime. Hedef kelime dışındaki her şey **A2–B1 düzeyinde** olsun: sık kelimeler, basit zamanlar, en çok bir yan cümle.
- **Bağlam anlamı tahmin ettirmeli.** Zıtlık, sonuç, açıklama ya da tanıdık bir durum ipucu verir.
  - İyi: "The school {allocated} more money to its library this year." (para + kütüphane → ayırmak)
  - Kötü: "They {allocated} it." (ipucu yok)
- Tanım cümlesi yazma ("To allocate means…"). Gerçek bir kullanım olsun.

## Soru cümlesi (`s`)

- **20–35 kelime, gerçek YDS/YÖKDİL cümlesi gibi** (kullanıcının kararı: soru cümleleri sınava yakın olsun).
  - Nesnel, akademik, bilgi veren bir cümle: "Research suggests…", "In many societies…".
  - Bir ya da iki yan cümle olabilir: which/that/while/as, ortaç öbekleri ("…, which found that…", "Faced with…").
  - Akademik kelimeler kullanılabilir.
- Cümle yine de **çözülebilir** olmalı:
  - Tek doğru cevabı bulduran bağlam ipucu açık olsun.
  - Hedef kelimeden daha nadir kelimeleri az kullan.
  - Okuyucu B1'den yukarı çıkmaya çalışıyor; çeviri cevaptan sonra gösterilir.
- Öğretme cümlesinden **farklı bir konu ve bağlam** seç.
- **Tek doğru cevap kuralı.** Beş şıktan yalnız biri dilbilgisi ve anlam bakımından cümleye uymalı.
  - Bir çeldirici de mantıklı olabiliyorsa çeldiriciyi değil **cümleyi** değiştir: bağlamı daralt, ipucu ekle.
  - Çeldirici "biraz garip ama olur" düzeyinde olmamalı, açıkça yanlış olmalı.
- Çeldiriciler aynı türden ve **aynı dilbilgisel biçimde** olur (cevap `allocated` ise `justified`, `delayed`…; cevap `-ing` ise hepsi `-ing`).
  İlk bakışta akla yatkın görünmeleri iyidir: aynı cümle yapısına girebilen, ama anlamca uymayan kelimeler.
- Çeldiricileri **yalnız verilen adaylardan** seç. Listenin başındakiler okuyucunun bildiği kelimelerdir, onları tercih et.
  Adaylar eş anlamlılara karşı önceden süzüldü, yine de cümleye uyanı seçme.
- Şıklardaki kelimeler cümlenin başka bir yerinde geçmesin.

### Boşluğa ne girer

| Kart türü | Boşluk | Çeldiriciler |
|---|---|---|
| Kelime, fiil (t1, t2) | Kartın kendisi, cümledeki çekimiyle: `allocated`, `significant`, `rapidly` | `aday`dan 4 kart, aynı çekimle |
| Edatlı fiil, phrasal verb, edatlı kalıp (t3, t4, t5) | Kartın tamamı, bitişik ve çekimli: `led to`, `carried out`, `lack of`, `is based on` | `aday`dan 4 kart, aynı çekimle |
| Eşdizim, `bicim: parca` (t8) | Yalnız fiil kısmı (`bosluk.parca`), çekimli; eşdizimin geri kalanı görünür | `aday_parca`dan 4 fiil, aynı çekimle, kimlik `null` |
| Eşdizim, `bicim: kelime` (t8) | Eşdizimin tamamı | `aday`dan 4 kart |
| Edat (t6) | Edatın kendisi | `aday_parca`dan 4 edat, kimlik `null` |
| Bağlaç (t7) | Bağlacın kendisi (cümle başındaysa büyük harfle) | `aday`dan 4 bağlaç |
| Fiil kalıbı (t9) | Yalnız fiil kısmı (`bosluk.kok`) çekimli; kalıbın geri kalanı (`to do`, `that`, `sb from doing`) cümlede görünür | `aday`daki kartların fiil kısmı, aynı çekimle |

- **Kartın gösterimindeki yer tutucular** (sb, sth, do, doing, parantez içi) cümlede gerçek öğelere dönüşür:
  - `allow sb to do` → "The new law ---- citizens to vote online." (`a: "allows"`)
  - `help (sb) (to) do` → "Mentors ---- new teachers adapt to the school." (`a: "help"`)
- **Eğik çizgili kartlarda** (`depend on/upon`, `research into/on`) seçeneklerden birini kullan.
- **Phrasal verb** bitişik kullanılır: "carried out the survey", "carried the survey out" değil.
- **Fiil kalıbında** (t9) çeldirici, kalıbı cümleye uymayan ya da anlamı uymayan bir fiil olur.
  - Örnek: "The law ---- companies to publish salary data." → `requires` doğru.
  - `suggests` (that ister), `prevents` (from doing ister), `makes` (yalın fiil ister) yanlış.
  - `diger_dogrular` alanında bu kalıpla da doğru olan parçalar varsa, çeldiricilerin onlarla doğru olmamasına dikkat et.

### Bağlaçlar (t7)

- Cümle, kartın **yapısına** uymalı:
  - Tam cümle (özne + fiil) → bağlaçtan sonra yan cümle gelir.
  - Yeni cümleyi bağlar → noktadan ya da noktalı virgülden sonra, virgülle: "…; however, …".
  - Eşit öğeleri bağlar → iki eşit öğe arasında durur.
  - Yalın fiil → bağlaçtan sonra yalın fiil gelir (`in order to learn`).
- Çeldiriciler işlevce **ya da** yapıca uymamalı. Bu, YDS'nin klasik tuzağıdır: although ile however, because ile so.
  Aynı işlevde ve aynı yapıda olanlar zaten aday listesinde yok.
- **İki parçalı bağlaçlarda** (`both ... and`, `either ... or`, `neither ... nor`, `not only ... but also`, `whether ... or`, `as ... as`, `so ... that`):
  - Cümlede iki boşluk olur: "---- teachers ---- parents".
  - `a` "neither / nor" biçiminde yazılır.
  - Çeldiriciler de çift olur: adaylardaki çiftler, yetmezse kimliği `null` olan çiftler ("both / and", "either / or", "so / that", "such / that", "as / as", "not only / but also", "whether / or", "neither / nor").
- **Not zorunlu** (1–2 cümle, Türkçe). İçinde şunlar olsun:
  - bağlacın anlamı ve arkasından ne geldiği;
  - en çekici çeldiricinin neden olmadığı.
  - Örnek: "although + tam cümle: '-mesine rağmen'. However olmaz: o, noktadan sonra yeni cümleyi bağlar."

## Türkçe çeviri

- **Doğal Türkçe** olsun, kelime kelime çeviri olmasın. Anlamı eksiksiz versin. Devrik ya da çeviri kokan yapı kullanma.
- İşaretli Türkçe parça, işaretli İngilizce parçanın karşılığıdır. Mümkünse kartın `anlam`ındaki karşılıklardan biri olsun, çekimli hâliyle.
  - allocate → `{ayırdı}` ya da `{tahsis etti}`
  - although → `{olmasına rağmen}`, `{-dığı hâlde}` türü bir parça
  - Okuyucu kartta öğrendiği anlamı cümlede görmeli.
- Türkçede karşılık dağılıyorsa en belirgin parçayı işaretle. Ek, kelimeyle birlikte işaretlenir: `{ayırdı}`, `{ayır}dı` değil.

## Konular (Sosyal Bilimler)

eğitim, ekonomi, tarih, toplum, psikoloji, hukuk, siyaset, kent, göç, nüfus, medya, kültür, sanat, çalışma, dil, felsefe, antropoloji, coğrafya.

- Bir partide konuları dağıt; aynı konu art arda üçten çok gelmesin.
- Kelimenin kendisi teknikse (chronic, climate change, artificial intelligence) sosyal yönünden kur:
  "chronic unemployment", "climate migration", "AI in classrooms".

## İçerik sınırları

- **Tamamen özgün yaz.** Kaynak kitaptan (Enes Özdemir tabloları), rakip uygulamalardan, ÖSYM/YDS/YÖKDİL sorularından cümle alma, uyarlama.
- Yazmayacakların:
  - yaşayan gerçek kişi, marka, siyasi parti;
  - dinî tartışma, şiddet ayrıntısı, cinsellik;
  - Türkiye iç siyaseti, tartışmalı güncel olaylar.
- **Tarihsel olgu yazıyorsan doğru olsun.** Emin değilsen genel tut: "In the nineteenth century, many European cities grew rapidly."
- **Uydurma kesin istatistik yazma** (yüzde, rakam). "A growing number of…", "nearly half of…" gibi genel ifadeler kullan.
- İngiliz yazımı kullan: organise, behaviour, centre, programme. Kartın yazımı neyse hedef kelimede o kalır.

## Not (`not`)

- Bağlaçlarda (t7) zorunlu, ötekilerde **yalnız gerçek bir karışıklık varsa** yazılır:
  - affect/effect, economic/economical, rise/raise;
  - edat farkı: "lack of" ama "be lacking in";
  - sık yapılan yanlış.
- Türkçe, en çok 160 karakter. Gerekmiyorsa `""`.

## Örnekler

```json
[
 {"id": "7|although|karşıtlık (zıtlık)", "o": {"en": "{Although} the museum was free, very few people visited it.", "tr": "Müze ücretsiz {olmasına rağmen} onu çok az kişi ziyaret etti.", "konu": "kültür"}, "s": {"en": "---- the new law was originally intended to protect small businesses from unfair competition, many owners complained that its rules were too complicated to follow without professional advice.", "a": "Although", "d": [["Because", "7|because|neden"], ["However", "7|however|karşıtlık"], ["Unless", "7|unless|koşul (olumsuz)"], ["So that", "7|so that|amaç"]], "tr": "Yeni yasa başlangıçta küçük işletmeleri haksız rekabetten korumayı {amaçlamasına rağmen} birçok işletme sahibi, kurallarına uzman desteği olmadan uymanın çok zor olduğundan yakındı.", "konu": "hukuk"}, "not": "although + tam cümle: '-mesine rağmen'. However olmaz: o, noktadan sonra yeni cümleyi bağlar; because ise neden bildirir."},
 {"id": "8|play a role (in)|", "o": {"en": "Parents {play} an important {role} in a child's education.", "tr": "Anne babalar, çocuğun eğitiminde önemli bir {rol oynar}.", "konu": "eğitim"}, "s": {"en": "Researchers increasingly argue that social media, which young people now use for several hours a day, ---- a growing role in shaping how they form and express their political opinions.", "a": "plays", "d": [["makes", null], ["solves", null], ["spends", null], ["pays", null]], "tr": "Araştırmacılar, gençlerin artık günde birkaç saatini ayırdığı sosyal medyanın, onların siyasi görüşlerini oluşturma ve dile getirme biçiminde giderek büyüyen bir {rol oynadığını} her geçen gün daha çok vurguluyor.", "konu": "medya"}, "not": ""}
]
```

## Çalışma sırası (üretim ajanı)

1. Girdideki her kart için iki cümleyi yaz, çeldiricileri seç, çevir.
2. Dosyayı yaz.
3. `.venv/bin/python -I veri/cumle_denetle.py <dosya>` çalıştır. **Hata** kalmayana kadar düzelt. **Uyarıları** tek tek gözden geçir.
4. Son okuma: her soru için beş şıkkı tek tek cümleye koy ve yalnız birinin uyduğundan emin ol.
