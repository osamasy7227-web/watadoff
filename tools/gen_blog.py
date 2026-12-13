#!/usr/bin/env python3
"""
Generate a trilingual blog for watadlux.com:
- /blog/index.html, /en/blog/index.html, /tr/blog/index.html → listing
- /blog/{slug}.html + /{lang}/blog/{slug}.html → each article
All articles share one authoritative content dict below.
"""
import os, re, json, html as htmllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://watadlux.com"
WA_PHONE = "905314532317"

# ---------- Articles ----------
# Each article: slug, date, {lang: {title, excerpt, cover, body_html}}
ARTICLES = [
    {
        "slug": "how-to-choose-dining-table",
        "date": "2026-12-08",
        "cover": "img/p/wdt-003-1.webp",
        "ar": {
            "title": "كيف تختار طاولة الطعام المناسبة لصالونك",
            "excerpt": "من مقاس الصالون لعدد الضيوف لنوع السطح — دليل كامل يساعدك تختار طاولة طعام تضل معك سنين.",
            "body": [
                ("طاولة الطعام أكثر قطعة بتقضي حولها وقت مع العيلة والضيوف. لذلك اختيارها مش تفصيل بسيط — في 4 عوامل أساسية لازم تاخذها بالحسبان."),
                ("<h2>1. المقاس يناسب الصالون</h2>"),
                ("القاعدة الذهبية: اترك على الأقل 90 سم من حواف الطاولة لأقرب جدار أو قطعة أثاث — حتى الكرسي يطلع ويدخل بسهولة والناس تمر من ورا الجالسين."),
                ("<ul><li><b>طاولة 160×90 سم</b> → تناسب صالون 3×4 م وتستوعب 6 أشخاص</li><li><b>طاولة 180×100 سم</b> → تناسب 3.5×4.5 م وتستوعب 6-8</li><li><b>طاولة 200×110 سم</b> → تناسب 4×5 م وتستوعب 8 بأريحية</li></ul>"),
                ("<h2>2. الشكل يطابق المساحة</h2>"),
                ("الطاولات المستطيلة تستغل المساحة أحسن بالصالونات الطويلة. الطاولات البيضاوية أنعم بالحركة والأمان مع الأطفال (بدون زوايا حادة). الطاولات الدائرية مثالية للصالونات الصغيرة والجلسات الحميمية — لكنها أقل كفاءة بعدد الأشخاص."),
                ("<h2>3. السطح يناسب أسلوب الحياة</h2>"),
                ("كل نوع سطح له مميزاته:"),
                ("<ul><li><b>HKC (سيراميك مضغوط)</b>: متين جداً، مقاوم للخدش والحرارة، يشبه الرخام لكن أخف وأرخص وما يمتص البقع. خيار ممتاز للعيلات</li><li><b>زجاج ضد الكسر (temperli)</b>: مظهر عصري شفاف، سهل التنظيف، لكن يبيّن أثار الأصابع</li><li><b>دف خشب أو HKC خشبي</b>: دافئ وكلاسيكي، لكن يحتاج عناية أكثر مع المياه الساخنة</li></ul>"),
                ("<h2>4. الهيكل يحدد الأناقة</h2>"),
                ("الهياكل المعدنية الحديثة (ذهبي، فضي كروم، أبيض) تعطي إحساس فخم وعصري، وتتحمل وزن أكبر من الأرجل الخشبية. التصاميم الفنية مثل الأنابيب المتدلية (orgue) أو القواعد X-crossed تحوّل الطاولة لقطعة فنية بحد ذاتها."),
                ("<h2>الخلاصة</h2>"),
                ("لا تشتري طاولة لمجرد منظرها بالصورة. قس الصالون أولاً، احسب عدد الكراسي اللي بدك إياها، فكر بالاستخدام اليومي، وبعدها اختر السطح والهيكل اللي يناسب أسلوبك."),
                ('<p>شوف تشكيلة <a href="/c/dining-tables.html">طاولات الطعام عند وتد</a> — كلها بإطار معدني فاخر مع ضمان جودة.</p>'),
            ],
        },
        "en": {
            "title": "How to Choose the Right Dining Table for Your Living Room",
            "excerpt": "From room size to guest count to surface type — a complete guide to pick a dining table that lasts for years.",
            "body": [
                ("The dining table is where you spend the most time with family and guests. Choosing it isn't a minor detail — there are 4 key factors to consider."),
                ("<h2>1. Size matches the room</h2>"),
                ("The golden rule: leave at least 90 cm from the table edges to the nearest wall or furniture piece — so chairs can be pulled out comfortably and people can walk behind seated guests."),
                ("<ul><li><b>160×90 cm table</b> → fits a 3×4 m room, seats 6</li><li><b>180×100 cm table</b> → fits 3.5×4.5 m, seats 6-8</li><li><b>200×110 cm table</b> → fits 4×5 m, seats 8 comfortably</li></ul>"),
                ("<h2>2. Shape matches the space</h2>"),
                ("Rectangular tables maximize space in long rooms. Oval tables are safer around children (no sharp corners). Round tables are ideal for small rooms and intimate gatherings — but seat fewer people."),
                ("<h2>3. Surface matches your lifestyle</h2>"),
                ("Each surface has advantages:"),
                ("<ul><li><b>HKC (sintered ceramic)</b>: extremely durable, scratch and heat resistant, looks like marble but lighter, cheaper, and doesn't absorb stains. Great for families</li><li><b>Tempered glass</b>: modern transparent look, easy to clean, but shows fingerprints</li><li><b>Wood panel or wood HKC</b>: warm and classic, needs more care with hot liquids</li></ul>"),
                ("<h2>4. The base defines elegance</h2>"),
                ("Modern metal bases (gold, silver chrome, white) give a luxurious contemporary feel and hold more weight than wooden legs. Artistic designs like orgue pipes or X-crossed bases turn the table into a sculptural piece."),
                ("<h2>Takeaway</h2>"),
                ("Don't buy a table just for how it looks in a photo. Measure the room first, calculate the chairs you need, think about daily use, then pick the surface and base that match your style."),
                ('<p>Browse <a href="/en/c/dining-tables.html">WATAD dining tables</a> — all with luxury metal bases and quality guarantee.</p>'),
            ],
        },
        "tr": {
            "title": "Oturma Odanız İçin Doğru Yemek Masası Nasıl Seçilir",
            "excerpt": "Oda ölçüsünden misafir sayısına, yüzey türüne kadar — yıllarca dayanacak bir yemek masası seçmek için tam rehber.",
            "body": [
                ("Yemek masası aile ve misafirlerle en çok vakit geçirdiğiniz yerdir. Seçimi önemsiz bir detay değildir — göz önünde bulundurmanız gereken 4 ana faktör vardır."),
                ("<h2>1. Boyut odaya uygun olmalı</h2>"),
                ("Altın kural: Masa kenarlarından en yakın duvara veya mobilyaya en az 90 cm bırakın — sandalyeler rahatça çekilebilsin ve oturanların arkasından geçilebilsin."),
                ("<ul><li><b>160×90 cm masa</b> → 3×4 m odaya uygun, 6 kişilik</li><li><b>180×100 cm masa</b> → 3.5×4.5 m odaya uygun, 6-8 kişilik</li><li><b>200×110 cm masa</b> → 4×5 m odaya uygun, 8 kişi rahat</li></ul>"),
                ("<h2>2. Şekil alana uygun olmalı</h2>"),
                ("Dikdörtgen masalar uzun odalarda alanı en iyi şekilde kullanır. Oval masalar çocuklu evlerde daha güvenlidir (keskin köşe yok). Yuvarlak masalar küçük odalar ve samimi buluşmalar için idealdir — ancak daha az kişi alır."),
                ("<h2>3. Yüzey yaşam tarzınıza uygun olmalı</h2>"),
                ("Her yüzeyin avantajları var:"),
                ("<ul><li><b>HKC (sinterlenmiş seramik)</b>: Çok dayanıklı, çizilme ve ısıya dayanıklı, mermere benzer ama daha hafif, daha ucuz ve leke tutmaz. Aileler için harika</li><li><b>Temperli cam</b>: Modern şeffaf görünüm, temizliği kolay, ancak parmak izi gösterir</li><li><b>Ahşap panel veya ahşap HKC</b>: Sıcak ve klasik, sıcak sıvılarla daha fazla özen gerektirir</li></ul>"),
                ("<h2>4. Zemin zarafeti belirler</h2>"),
                ("Modern metal zeminler (altın, krom gümüş, beyaz) lüks çağdaş bir his verir ve ahşap ayaklardan daha fazla ağırlık taşır. Orgue boruları veya X-crossed zeminler gibi sanatsal tasarımlar masayı heykel parçasına dönüştürür."),
                ("<h2>Özet</h2>"),
                ("Bir masayı sadece fotoğrafta nasıl göründüğü için almayın. Önce odayı ölçün, ihtiyacınız olan sandalye sayısını hesaplayın, günlük kullanımı düşünün, sonra tarzınıza uygun yüzey ve zemini seçin."),
                ('<p><a href="/tr/c/dining-tables.html">WATAD yemek masalarını</a> inceleyin — hepsi lüks metal zeminli ve kalite garantili.</p>'),
            ],
        },
    },
    {
        "slug": "metal-coffee-tables-guide",
        "date": "2026-12-08",
        "cover": "img/p/wtb1-017-1.webp",
        "ar": {
            "title": "طاولات الوسط المعدنية: دليل الاختيار والعناية",
            "excerpt": "تصاميم، أحجام، أسطح، ونصائح عناية — كل شي لازم تعرفو قبل ما تختار طاولة وسط لصالونك.",
            "body": [
                ("طاولة الوسط هي القطعة اللي تجمع الصالون — محط النظر وأهم قطعة وظيفية. اختيارها الصح يرفع المظهر العام للصالون كلو."),
                ("<h2>الأشكال وأي شكل يناسبك</h2>"),
                ("<ul><li><b>الدائرية</b>: آمنة مع الأطفال، تسمح بالحركة الحرة حوالها، مثالية للصالونات الصغيرة والمتوسطة. تناسب جلسات L-shape</li><li><b>المستطيلة</b>: تستغل المساحة أحسن أمام الكنبة الطويلة، تعطي إحساس كلاسيكي-فخم</li><li><b>المربعة</b>: مثالية للجلسات المربعة، بتعطي توازن بصري</li><li><b>أطقم 2 أو 3 بعضها فوق بعض (nesting)</b>: مرونة عالية — تفصلها لما تحتاج مساحة أكثر وتجمعها لما ما تحتاج</li></ul>"),
                ("<h2>الأسطح: أيش يناسب استخدامك</h2>"),
                ("<ul><li><b>زجاج برونزي ضد الكسر</b>: لامع وعصري، يعكس الضوء ويعطي إحساس أوسع للصالون</li><li><b>HKC</b>: متين جداً، شبه الرخام بلون أبيض بعروق أو أسود بعروق</li><li><b>دف خشب</b>: دافئ وكلاسيكي، لكن يحتاج يبعد عن المشروبات الحارة</li></ul>"),
                ("<h2>الهياكل الفنية</h2>"),
                ("هاي نقطة قوة الطاولات المعدنية الفاخرة. التصاميم المميزة اللي تحوّل الطاولة لقطعة فنية بحد ذاتها:"),
                ("<ul><li><b>الأعمدة الأورغان</b>: أنابيب معدنية عمودية متدلية — إحساس موسيقي</li><li><b>الحلقات المتشابكة</b>: شكل كروي ديناميكي فني</li><li><b>Sunburst (الشمس المشعة)</b>: قضبان متفرعة من مركز واحد</li><li><b>Art Deco بأعمدة مضلّعة</b>: راقي كلاسيكي بلمسة حديثة</li></ul>"),
                ("<h2>نصائح العناية</h2>"),
                ("<ul><li>مسح يومي بقطعة قماش ناعمة</li><li>للزجاج: منظف زجاج + قطعة مايكروفايبر لإزالة أثار الأصابع</li><li>للHKC: قطعة قماش رطبة فقط، بدون مواد كاشطة</li><li>للهيكل الذهبي: ابعدو عن الرطوبة الزائدة وتجنب المنظفات الحمضية</li></ul>"),
                ('<p>شوف تشكيلة <a href="/c/coffee-side-tables.html">طاولات الوسط والجانبية</a> — أكثر من 100 تصميم بجميع المقاسات والأشكال.</p>'),
            ],
        },
        "en": {
            "title": "Metal Coffee Tables: Selection & Care Guide",
            "excerpt": "Designs, sizes, surfaces, and care tips — everything you need to know before choosing a coffee table.",
            "body": [
                ("The coffee table is what ties the living room together — the visual focal point and most functional piece. Choosing right lifts the whole room's appearance."),
                ("<h2>Shapes and which suits you</h2>"),
                ("<ul><li><b>Round</b>: safe with children, allows free movement around, ideal for small-to-medium rooms. Fits L-shape sofas</li><li><b>Rectangular</b>: best use of space in front of a long sofa, gives a classic-luxurious feel</li><li><b>Square</b>: ideal for square seating arrangements, visually balanced</li><li><b>Nesting sets of 2 or 3</b>: high flexibility — separate when you need more surface, nest when you don't</li></ul>"),
                ("<h2>Surfaces: what suits your use</h2>"),
                ("<ul><li><b>Tempered bronze glass</b>: glossy and modern, reflects light and makes the room feel larger</li><li><b>HKC</b>: extremely durable, marble-like in white with veining or black with veining</li><li><b>Wood panel</b>: warm and classic, keep away from hot drinks</li></ul>"),
                ("<h2>Artistic bases</h2>"),
                ("This is where luxury metal tables stand out. Distinctive designs that turn the table into a sculptural piece:"),
                ("<ul><li><b>Orgue columns</b>: dangling vertical metal pipes — musical feel</li><li><b>Interwoven rings</b>: dynamic artistic spherical shape</li><li><b>Sunburst</b>: rays branching from a central point</li><li><b>Art Deco with fluted columns</b>: refined classic with modern touch</li></ul>"),
                ("<h2>Care tips</h2>"),
                ("<ul><li>Daily wipe with a soft cloth</li><li>For glass: glass cleaner + microfiber to remove fingerprints</li><li>For HKC: damp cloth only, no abrasive materials</li><li>For gold bases: keep away from excess moisture and avoid acidic cleaners</li></ul>"),
                ('<p>Browse the <a href="/en/c/coffee-side-tables.html">coffee and side tables collection</a> — over 100 designs in all sizes and shapes.</p>'),
            ],
        },
        "tr": {
            "title": "Metal Orta Sehpalar: Seçim ve Bakım Rehberi",
            "excerpt": "Tasarımlar, boyutlar, yüzeyler ve bakım ipuçları — orta sehpa seçmeden önce bilmeniz gereken her şey.",
            "body": [
                ("Orta sehpa, oturma odasını bir araya getiren parçadır — görsel odak noktası ve en işlevsel parçadır. Doğru seçim tüm odanın görünümünü yükseltir."),
                ("<h2>Şekiller ve hangisi size uygun</h2>"),
                ("<ul><li><b>Yuvarlak</b>: çocuklu evlerde güvenli, etrafında rahat hareket sağlar, küçük ve orta odalar için idealdir. L-şekilli koltuklara uyum sağlar</li><li><b>Dikdörtgen</b>: uzun koltuk önünde alanı en iyi kullanır, klasik-lüks his verir</li><li><b>Kare</b>: kare oturma düzenleri için ideal, görsel olarak dengeli</li><li><b>2'li veya 3'lü zigon takımlar</b>: yüksek esneklik — daha fazla yüzeye ihtiyacınız olduğunda ayırın, olmadığında iç içe geçirin</li></ul>"),
                ("<h2>Yüzeyler: kullanımınıza uygun olan</h2>"),
                ("<ul><li><b>Temperli bronz cam</b>: parlak ve modern, ışığı yansıtır ve odayı daha büyük gösterir</li><li><b>HKC</b>: son derece dayanıklı, damarlı beyaz veya damarlı siyah mermere benzer</li><li><b>Ahşap panel</b>: sıcak ve klasik, sıcak içeceklerden uzak tutun</li></ul>"),
                ("<h2>Sanatsal zeminler</h2>"),
                ("Lüks metal masaların öne çıktığı nokta burasıdır. Masayı heykel parçasına dönüştüren özel tasarımlar:"),
                ("<ul><li><b>Orgue sütunlar</b>: sarkık dikey metal borular — müzikal his</li><li><b>İç içe geçmiş halkalar</b>: dinamik sanatsal küresel şekil</li><li><b>Sunburst (güneş ışığı)</b>: merkezi bir noktadan dallanan ışınlar</li><li><b>Fluted sütunlu Art Deco</b>: modern dokunuşlu zarif klasik</li></ul>"),
                ("<h2>Bakım ipuçları</h2>"),
                ("<ul><li>Her gün yumuşak bir bezle silin</li><li>Cam için: parmak izlerini çıkarmak için cam temizleyici + mikrofiber</li><li>HKC için: sadece nemli bez, aşındırıcı malzeme yok</li><li>Altın zeminler için: aşırı nemden uzak tutun ve asidik temizleyicilerden kaçının</li></ul>"),
                ('<p><a href="/tr/c/coffee-side-tables.html">Orta ve yan sehpa koleksiyonunu</a> inceleyin — her boyutta ve şekilde 100\'den fazla tasarım.</p>'),
            ],
        },
    },
    {
        "slug": "console-entrance-guide",
        "date": "2026-12-08",
        "cover": "img/p/wcn-001-1.webp",
        "ar": {
            "title": "الكونسول: القطعة الذهبية لمدخل بيتك",
            "excerpt": "ليش كل بيت فخم لازم يكون في كونسول عند المدخل — وكيف تختار الحجم والشكل المناسب.",
            "body": [
                ("الكونسول هو انطباع أول الزائر لما يفوت على بيتك. قطعة صغيرة بتأثير كبير — تجمع الوظيفة (مكان للمفاتيح والهاتف وبوكيه ورد) مع المظهر الفخم."),
                ("<h2>لماذا كل بيت فخم فيه كونسول؟</h2>"),
                ("<ul><li><b>انطباع أول قوي</b>: أول ما يفوت الزائر يشوف الكونسول — بيعطي إيحاء للذوق العام للبيت</li><li><b>عملي</b>: مساحة لترك المفاتيح، الهاتف، البريد، أو كتاب قراءة</li><li><b>مرآة مطابقة</b>: الكثير من موديلاتنا تجي مع مرآة — تضيف ضوء وعمق للمدخل</li><li><b>مسرح للديكور</b>: فاز، لمبة، صور عائلية، أو تمثال فني</li></ul>"),
                ("<h2>الأشكال المتوفرة</h2>"),
                ("<ul><li><b>كونسول مستطيل بارتفاع عالي (80-85 سم)</b>: الأكثر شيوعاً، مناسب لمعظم المداخل</li><li><b>كونسول بيضاوي</b>: أنعم بالحركة، آمن مع الأطفال</li><li><b>كونسول بتصاميم فنية (شلال، خطوط، شمس، فازة)</b>: قطع فنية بحد ذاتها</li></ul>"),
                ("<h2>كيف تختار المقاس؟</h2>"),
                ("<ul><li>العرض: يفضل يكون 60-70% من عرض الجدار المخصص له</li><li>العمق: 30-40 سم كافي، أعمق من هيك بيضيّق الممر</li><li>الارتفاع: 80-85 سم حتى يكون بمستوى حزام الزائر البالغ</li></ul>"),
                ("<h2>نصائح التنسيق</h2>"),
                ("<ul><li>المرآة فوق الكونسول: بارتفاع 15-20 سم فوق السطح</li><li>تنسيق الألوان: ذهبي الكونسول مع إطار ذهبي للمرآة</li><li>الإضاءة: أباجورة صغيرة أو شمعدان يضيف دفء</li><li>الديكور: بوكيه ورد موسمي، فاز بيضاوي، أو تمثال فني صغير</li></ul>"),
                ('<p>شوف <a href="/c/consoles.html">تشكيلة كونسولات وتد</a> — 18 موديل بإطار ذهبي أو فضي، كثير منها مع مرآة مطابقة.</p>'),
            ],
        },
        "en": {
            "title": "The Console: The Golden Piece for Your Entrance",
            "excerpt": "Why every elegant home should have a console at the entrance — and how to choose the right size and shape.",
            "body": [
                ("The console is the first impression a visitor gets when entering your home. A small piece with a big impact — combining function (a place for keys, phone, flowers) with luxurious appearance."),
                ("<h2>Why every elegant home has a console</h2>"),
                ("<ul><li><b>Strong first impression</b>: the first thing a visitor sees is the console — it conveys the overall taste of the home</li><li><b>Practical</b>: space for keys, phone, mail, or a reading book</li><li><b>Matching mirror</b>: many of our models come with a mirror — adding light and depth to the entrance</li><li><b>Decor stage</b>: vase, lamp, family photos, or an artistic sculpture</li></ul>"),
                ("<h2>Available shapes</h2>"),
                ("<ul><li><b>Tall rectangular console (80-85 cm)</b>: most common, fits most entrances</li><li><b>Oval console</b>: smoother in flow, safer with children</li><li><b>Artistic designs (waterfall, lines, sun, vase)</b>: artistic pieces in themselves</li></ul>"),
                ("<h2>How to choose the size</h2>"),
                ("<ul><li>Width: should be 60-70% of the wall width dedicated to it</li><li>Depth: 30-40 cm is enough — deeper narrows the corridor</li><li>Height: 80-85 cm so it's at the waist level of an adult visitor</li></ul>"),
                ("<h2>Styling tips</h2>"),
                ("<ul><li>Mirror above the console: 15-20 cm above the surface</li><li>Color coordination: gold console with gold frame mirror</li><li>Lighting: a small lamp or candelabra adds warmth</li><li>Decor: seasonal flower bouquet, oval vase, or small artistic sculpture</li></ul>"),
                ('<p>Browse <a href="/en/c/consoles.html">WATAD consoles collection</a> — 18 models with gold or silver frames, many with matching mirror.</p>'),
            ],
        },
        "tr": {
            "title": "Dresuar: Evinizin Girişi İçin Altın Parça",
            "excerpt": "Her zarif evin girişinde neden bir dresuar bulunmalı — doğru boyut ve şekli nasıl seçersiniz.",
            "body": [
                ("Dresuar, bir ziyaretçinin evinize girdiğinde edindiği ilk izlenimdir. Büyük etkisi olan küçük bir parça — işlevi (anahtar, telefon, çiçek için yer) lüks görünümle birleştirir."),
                ("<h2>Neden her zarif evde bir dresuar var</h2>"),
                ("<ul><li><b>Güçlü ilk izlenim</b>: ziyaretçinin gördüğü ilk şey dresuardır — evin genel zevkini aktarır</li><li><b>Pratik</b>: anahtar, telefon, posta veya okuma kitabı için yer</li><li><b>Eşleşen ayna</b>: modellerimizin çoğu aynayla gelir — girişe ışık ve derinlik katar</li><li><b>Dekor sahnesi</b>: vazo, lamba, aile fotoğrafları veya sanatsal heykel</li></ul>"),
                ("<h2>Mevcut şekiller</h2>"),
                ("<ul><li><b>Uzun dikdörtgen dresuar (80-85 cm)</b>: en yaygın, çoğu girişe uyar</li><li><b>Oval dresuar</b>: akışta daha yumuşak, çocuklarla güvenli</li><li><b>Sanatsal tasarımlar (şelale, çizgiler, güneş, vazo)</b>: kendi başlarına sanatsal parçalar</li></ul>"),
                ("<h2>Boyut nasıl seçilir</h2>"),
                ("<ul><li>Genişlik: ayrılan duvar genişliğinin %60-70'i olmalı</li><li>Derinlik: 30-40 cm yeterli — daha derin koridoru daraltır</li><li>Yükseklik: yetişkin ziyaretçinin bel hizasında olması için 80-85 cm</li></ul>"),
                ("<h2>Stilleme ipuçları</h2>"),
                ("<ul><li>Dresuarın üzerindeki ayna: yüzeyden 15-20 cm yukarıda</li><li>Renk koordinasyonu: altın dresuar + altın çerçeveli ayna</li><li>Aydınlatma: küçük lamba veya şamdan sıcaklık katar</li><li>Dekor: mevsimsel çiçek buketi, oval vazo veya küçük sanatsal heykel</li></ul>"),
                ('<p><a href="/tr/c/consoles.html">WATAD dresuar koleksiyonunu</a> inceleyin — altın veya gümüş çerçeveli 18 model, çoğu eşleşen aynalı.</p>'),
            ],
        },
    },
    {
        "slug": "shipping-furniture-turkey-europe",
        "date": "2026-12-08",
        "cover": "img/p/wdt-003-2.webp",
        "ar": {
            "title": "دليل شحن الأثاث من تركيا لأوروبا",
            "excerpt": "تعرف على خطوات الشحن، التكلفة التقريبية، الوقت المتوقع، والمستندات المطلوبة لاستيراد أثاث من تركيا لأوروبا.",
            "body": [
                ("تركيا من أكبر مصدّري الأثاث للعالم، بسبب جودة التصنيع والأسعار التنافسية. إذا كنت بأوروبا ومهتم باستيراد أثاث من تركيا، هذا الدليل يعطيك الصورة الكاملة."),
                ("<h2>طرق الشحن</h2>"),
                ("<ul><li><b>شاحنة بري (ترانزيت)</b>: الأكثر شيوعاً لأوروبا. الوقت: 5-10 أيام حسب البلد. التكلفة: متوسطة</li><li><b>كونتينر بحري</b>: مناسب للطلبات الكبيرة (أكثر من 20 قطعة). الوقت: 15-25 يوم. التكلفة: أرخص لكل قطعة إذا الحجم كبير</li><li><b>شحن جوي</b>: سريع جداً (3-5 أيام) لكن مكلف جداً — نادراً يستعمل للأثاث</li></ul>"),
                ("<h2>التكلفة التقريبية</h2>"),
                ("التكلفة تعتمد على وزن وحجم القطعة، البلد المقصود، وشركة الشحن. أرقام تقريبية لشحن طقم طاولة طعام كامل بري:"),
                ("<ul><li>ألمانيا، النمسا: 400-700 يورو</li><li>فرنسا، هولندا، بلجيكا: 450-750 يورو</li><li>الدول الاسكندنافية: 600-900 يورو</li><li>إسبانيا، إيطاليا: 500-800 يورو</li></ul>"),
                ("<p><i>الأرقام تقديرية فقط ومعتمدة على ظروف السوق وقت الشحن.</i></p>"),
                ("<h2>الرسوم الجمركية والضريبة</h2>"),
                ("<ul><li>تركيا عندها اتفاقية الاتحاد الجمركي مع الاتحاد الأوروبي — معظم السلع بدون رسوم جمركية</li><li>ضريبة القيمة المضافة (VAT) تدفع بالبلد المستورد (19-27% حسب البلد)</li><li>بعض الدول تتطلب شهادة منشأ (Certificate of Origin)</li></ul>"),
                ("<h2>كيف نساعدك في وتد؟</h2>"),
                ("<ul><li>نرتب الشحن مع شركة شحن موثوقة بإسطنبول</li><li>التغليف الاحترافي بالرغوة والكرتون المقوّى</li><li>تأمين على الشحنة ضد الكسر والفقدان</li><li>متابعة الشحنة حتى باب بيتك</li></ul>"),
                ('<p>للاستفسار عن شحن طلبك لبلدك، <a href="https://wa.me/' + WA_PHONE + '">تواصل معنا عبر واتساب</a> مع ذكر:</p>'),
                ("<ol><li>البلد والمدينة</li><li>الأكواد المطلوبة من <a href='/collections.html'>الكتالوج</a></li><li>هل عندك عنوان شحن (منزل، مستودع، شركة)؟</li></ol>"),
            ],
        },
        "en": {
            "title": "Guide to Shipping Furniture from Turkey to Europe",
            "excerpt": "Learn the shipping steps, approximate cost, expected time, and required documents to import furniture from Turkey to Europe.",
            "body": [
                ("Turkey is one of the world's largest furniture exporters, thanks to manufacturing quality and competitive prices. If you're in Europe and interested in importing furniture from Turkey, this guide gives you the complete picture."),
                ("<h2>Shipping methods</h2>"),
                ("<ul><li><b>Road transit truck</b>: most common for Europe. Time: 5-10 days depending on country. Cost: moderate</li><li><b>Sea container</b>: suitable for large orders (20+ pieces). Time: 15-25 days. Cost: cheaper per piece for large volumes</li><li><b>Air freight</b>: very fast (3-5 days) but very expensive — rarely used for furniture</li></ul>"),
                ("<h2>Approximate cost</h2>"),
                ("Cost depends on weight and volume of the piece, destination country, and shipping company. Approximate figures for shipping a complete dining set by road:"),
                ("<ul><li>Germany, Austria: €400-700</li><li>France, Netherlands, Belgium: €450-750</li><li>Scandinavian countries: €600-900</li><li>Spain, Italy: €500-800</li></ul>"),
                ("<p><i>Figures are estimates only and depend on market conditions at shipping time.</i></p>"),
                ("<h2>Customs and taxes</h2>"),
                ("<ul><li>Turkey has a Customs Union agreement with the EU — most goods are duty-free</li><li>VAT is paid in the importing country (19-27% depending on country)</li><li>Some countries require a Certificate of Origin</li></ul>"),
                ("<h2>How we help at WATAD</h2>"),
                ("<ul><li>Arrange shipping with a trusted Istanbul-based company</li><li>Professional packaging with foam and reinforced cardboard</li><li>Shipment insurance against breakage and loss</li><li>Tracking all the way to your door</li></ul>"),
                ('<p>For a shipping quote to your country, <a href="https://wa.me/' + WA_PHONE + '">contact us on WhatsApp</a> and include:</p>'),
                ("<ol><li>Country and city</li><li>Product codes from the <a href='/en/collections.html'>catalog</a></li><li>Do you have a shipping address (home, warehouse, business)?</li></ol>"),
            ],
        },
        "tr": {
            "title": "Türkiye'den Avrupa'ya Mobilya Nakliye Rehberi",
            "excerpt": "Türkiye'den Avrupa'ya mobilya ithal etmek için nakliye adımları, yaklaşık maliyet, beklenen süre ve gerekli belgeler.",
            "body": [
                ("Türkiye, üretim kalitesi ve rekabetçi fiyatları sayesinde dünyanın en büyük mobilya ihracatçılarından biridir. Avrupa'daysanız ve Türkiye'den mobilya ithal etmekle ilgileniyorsanız, bu rehber size tam bir resim sunar."),
                ("<h2>Nakliye yöntemleri</h2>"),
                ("<ul><li><b>Karayolu TIR</b>: Avrupa için en yaygın. Süre: ülkeye göre 5-10 gün. Maliyet: orta</li><li><b>Deniz konteyneri</b>: büyük siparişler (20+ parça) için uygun. Süre: 15-25 gün. Maliyet: büyük hacimlerde parça başına daha ucuz</li><li><b>Hava kargo</b>: çok hızlı (3-5 gün) ama çok pahalı — mobilya için nadiren kullanılır</li></ul>"),
                ("<h2>Yaklaşık maliyet</h2>"),
                ("Maliyet; parçanın ağırlık ve hacmine, hedef ülkeye ve nakliye şirketine bağlıdır. Tam bir yemek takımını karayoluyla göndermek için yaklaşık rakamlar:"),
                ("<ul><li>Almanya, Avusturya: 400-700 €</li><li>Fransa, Hollanda, Belçika: 450-750 €</li><li>İskandinav ülkeleri: 600-900 €</li><li>İspanya, İtalya: 500-800 €</li></ul>"),
                ("<p><i>Rakamlar yalnızca tahminidir ve nakliye zamanındaki piyasa koşullarına bağlıdır.</i></p>"),
                ("<h2>Gümrük ve vergiler</h2>"),
                ("<ul><li>Türkiye'nin AB ile Gümrük Birliği anlaşması vardır — çoğu mal gümrük vergisizdir</li><li>KDV ithalat ülkesinde ödenir (ülkeye göre %19-27)</li><li>Bazı ülkeler Menşe Şahadetnamesi gerektirir</li></ul>"),
                ("<h2>WATAD olarak nasıl yardımcı oluyoruz</h2>"),
                ("<ul><li>İstanbul merkezli güvenilir bir şirketle nakliye düzenleriz</li><li>Köpük ve takviyeli karton ile profesyonel paketleme</li><li>Kırılma ve kayıp için gönderi sigortası</li><li>Kapınıza kadar takip</li></ul>"),
                ('<p>Ülkenize nakliye teklifi için <a href="https://wa.me/' + WA_PHONE + '">WhatsApp\'tan iletişime geçin</a> ve ekleyin:</p>'),
                ("<ol><li>Ülke ve şehir</li><li><a href='/tr/collections.html'>Katalog</a> ürün kodları</li><li>Teslimat adresiniz var mı (ev, depo, işyeri)?</li></ol>"),
            ],
        },
    },
    {
        "slug": "metal-furniture-trends-2026",
        "date": "2026-12-08",
        "cover": "img/p/wtv-004-1.webp",
        "ar": {
            "title": "اتجاهات تصميم الأثاث المعدني لعام 2026",
            "excerpt": "ذهبي بارز، تصاميم فنية جريئة، أسطح HKC، وشاشات LED ديكورية — أبرز الاتجاهات هالسنة.",
            "body": [
                ("عالم الأثاث المعدني الفاخر بتطور مستمر. 2026 هي سنة الجرأة والفخامة الحديثة — إليك أبرز الاتجاهات اللي شفناها."),
                ("<h2>1. الذهبي يسود الصالونات</h2>"),
                ("بعد سنوات من الكروم الفضي والأسود المات، الذهبي رجع بقوة — لكن بلمسة عصرية. الذهبي الدافئ (brass gold) مع الأسود المات أو الأبيض الناصع هو الاتفاق الأشيك هالسنة."),
                ("<h2>2. التصاميم الفنية الجريئة</h2>"),
                ("الطاولات والكونسولات ما عادت بس قطع وظيفية — هي قطع فنية. تصاميم Art Deco، أعمدة الأورغان، الحلقات المتشابكة، والـ Sunburst تحوّل القطعة لمحط النظر."),
                ("<h2>3. أسطح HKC بدل الرخام</h2>"),
                ("الرخام الطبيعي غالي، ثقيل، ويمتص البقع. HKC (سيراميك مضغوط) يعطي نفس الجمال — أبيض بعروق ذهبية أو رمادية أو أسود بعروق بيضاء — لكنه أخف 5 مرات، ما يمتص، ومقاوم للخدش والحرارة."),
                ("<h2>4. شاشات LED الديكورية في طاولات الشاشة</h2>"),
                ("<p><i>ملاحظة: الشاشات اللي بشكل مدفأة هي شاشات LED بصرية فقط — تعرض مشهد نار افتراضي، بدون حرارة ولا نار حقيقية. تعمل على كهرباء 220V.</i></p>"),
                ("هاي من أكثر الترندات انتشاراً — طاولات شاشة بشاشة LED وسطية تعرض مشهد المدفأة والجمر. تعطي إحساس دافئ شتوي بدون مخاطر النار الحقيقية. مثالية للصالونات العصرية."),
                ("<h2>5. الأطقم المتكاملة (sets)</h2>"),
                ("بدل ما تختار قطعة قطعة، التوجه صار للأطقم المتكاملة — طقم طعام (طاولة + 6-8 كراسي)، طقم جلوس (كنبة + كرسيين + طاولة قهوة)، طقم 3 طاولات جانبية nesting. تضمن تناسق كامل."),
                ("<h2>6. المراجيح الداخلية للتراسات والصالات</h2>"),
                ("المراجيح الفردية بتصميم قطرة أو دائرة تضيف لمسة فنية ومكان استرخاء. مناسبة للتراسات، البلكونات الفسيحة، وحتى زوايا الصالات الحديثة."),
                ('<p>استكشف <a href="/collections.html">كل تشكيلة وتد</a> — 259 قطعة بتصاميم تناسب اتجاهات 2026.</p>'),
            ],
        },
        "en": {
            "title": "Metal Furniture Design Trends for 2026",
            "excerpt": "Bold gold, daring artistic designs, HKC surfaces, and decorative LED fireplaces — the top trends this year.",
            "body": [
                ("The luxury metal furniture world is constantly evolving. 2026 is the year of boldness and modern elegance — here are the top trends we're seeing."),
                ("<h2>1. Gold dominates living rooms</h2>"),
                ("After years of silver chrome and matte black, gold is back in force — but with a modern touch. Warm brass gold paired with matte black or crisp white is this year's chicest combination."),
                ("<h2>2. Bold artistic designs</h2>"),
                ("Tables and consoles are no longer just functional pieces — they're art. Art Deco designs, orgue columns, interwoven rings, and sunburst patterns turn the piece into a focal point."),
                ("<h2>3. HKC surfaces replacing marble</h2>"),
                ("Natural marble is expensive, heavy, and absorbs stains. HKC (sintered ceramic) gives the same beauty — white with gold or gray veining or black with white veining — but is 5× lighter, non-absorbent, and scratch and heat resistant."),
                ("<h2>4. Decorative LED fireplace TV units</h2>"),
                ("<p><i>Note: Fireplace-shaped screens are LED visual-only displays — showing a virtual fire scene, with no heat or real flame. They operate on 220V electricity.</i></p>"),
                ("One of the most popular trends — TV units with a central LED screen showing a fireplace and embers scene. They give a warm winter feel without the risks of real fire. Ideal for modern living rooms."),
                ("<h2>5. Complete sets</h2>"),
                ("Instead of picking piece by piece, the trend is complete sets — dining set (table + 6-8 chairs), seating set (sofa + 2 chairs + coffee table), 3-piece nesting side table set. Guarantees full coordination."),
                ("<h2>6. Indoor swings for terraces and lounges</h2>"),
                ("Single swings in teardrop or round designs add an artistic touch and a relaxation spot. Suitable for terraces, spacious balconies, and even corners of modern lounges."),
                ('<p>Explore <a href="/en/collections.html">the full WATAD collection</a> — 259 pieces with designs that match 2026 trends.</p>'),
            ],
        },
        "tr": {
            "title": "2026 Metal Mobilya Tasarım Trendleri",
            "excerpt": "Cesur altın, cesur sanatsal tasarımlar, HKC yüzeyler ve dekoratif LED şömineler — bu yılın en iyi trendleri.",
            "body": [
                ("Lüks metal mobilya dünyası sürekli gelişiyor. 2026, cesaret ve modern zarafet yılı — gördüğümüz en önemli trendler şunlar."),
                ("<h2>1. Altın oturma odalarına hakim</h2>"),
                ("Yıllarca süren krom gümüş ve mat siyahtan sonra altın güçlü bir şekilde geri döndü — ama modern bir dokunuşla. Sıcak pirinç altın, mat siyah veya net beyazla eşleştirildiğinde bu yılın en şık kombinasyonudur."),
                ("<h2>2. Cesur sanatsal tasarımlar</h2>"),
                ("Masalar ve dresuarlar artık sadece işlevsel parçalar değil — sanattır. Art Deco tasarımlar, orgue sütunlar, iç içe geçmiş halkalar ve sunburst desenleri parçayı odak noktasına dönüştürür."),
                ("<h2>3. Mermer yerine HKC yüzeyler</h2>"),
                ("Doğal mermer pahalı, ağır ve lekeleri emer. HKC (sinterlenmiş seramik) aynı güzelliği verir — altın veya gri damarlı beyaz veya beyaz damarlı siyah — ancak 5 kat daha hafif, emmez, çizilme ve ısıya dayanıklıdır."),
                ("<h2>4. Dekoratif LED şömineli TV üniteleri</h2>"),
                ("<p><i>Not: Şömine şeklindeki ekranlar yalnızca LED görsel ekranlardır — sanal bir ateş sahnesi gösterirler, ısı veya gerçek alev yok. 220V elektrikle çalışırlar.</i></p>"),
                ("En popüler trendlerden biri — şömine ve kor sahnesi gösteren merkezi bir LED ekranlı TV üniteleri. Gerçek ateşin riskleri olmadan sıcak bir kış hissi verirler. Modern oturma odaları için idealdir."),
                ("<h2>5. Komple takımlar</h2>"),
                ("Parça parça seçmek yerine, trend komple takımlar — yemek takımı (masa + 6-8 sandalye), oturma takımı (koltuk + 2 sandalye + orta sehpa), 3'lü zigon yan sehpa takımı. Tam koordinasyonu garanti eder."),
                ("<h2>6. Teraslar ve salonlar için iç mekan salıncakları</h2>"),
                ("Damla veya yuvarlak tasarımlı tekli salıncaklar sanatsal bir dokunuş ve rahatlama noktası ekler. Teraslar, geniş balkonlar ve hatta modern salon köşeleri için uygundur."),
                ('<p><a href="/tr/collections.html">Tüm WATAD koleksiyonunu</a> keşfedin — 2026 trendlerine uygun tasarımlarla 259 parça.</p>'),
            ],
        },
    },
]

# ---------- Templates ----------
LANG_UI = {
    "ar": {
        "dir": "rtl", "locale": "ar_AR",
        "home": "الرئيسية", "collections": "المجموعات", "about": "من نحن",
        "contact": "تواصل", "blog": "المدونة",
        "want_quote": "اطلب عرض سعر",
        "all_articles": "كل المقالات",
        "published": "نُشر",
        "share_wa": "شارك على واتساب",
        "read_more": "اقرأ المزيد ←",
        "wa_ask": "محتاج مساعدة باختيار قطعة؟ تواصل معنا",
        "footer_tag": "أثاث معدني فاخر من إسطنبول.",
        "policies": "سياساتنا",
        "cancel_policy": "سياسة الإلغاء والاسترجاع",
    },
    "en": {
        "dir": "ltr", "locale": "en_US",
        "home": "Home", "collections": "Collections", "about": "About",
        "contact": "Contact", "blog": "Blog",
        "want_quote": "Request a quote",
        "all_articles": "All articles",
        "published": "Published",
        "share_wa": "Share on WhatsApp",
        "read_more": "Read more →",
        "wa_ask": "Need help choosing a piece? Contact us",
        "footer_tag": "Luxury metal furniture from Istanbul.",
        "policies": "Policies",
        "cancel_policy": "Returns & cancellation policy",
    },
    "tr": {
        "dir": "ltr", "locale": "tr_TR",
        "home": "Ana sayfa", "collections": "Koleksiyonlar", "about": "Hakkımızda",
        "contact": "İletişim", "blog": "Blog",
        "want_quote": "Fiyat teklifi iste",
        "all_articles": "Tüm yazılar",
        "published": "Yayınlandı",
        "share_wa": "WhatsApp'ta paylaş",
        "read_more": "Devamını oku →",
        "wa_ask": "Parça seçerken yardıma mı ihtiyacınız var? Bizimle iletişime geçin",
        "footer_tag": "İstanbul'dan lüks metal mobilya.",
        "policies": "Politikalarımız",
        "cancel_policy": "İptal ve iade politikası",
    },
}


def esc(s):
    return htmllib.escape(s or "", quote=True)


def lang_prefix(lang):
    return "" if lang == "ar" else f"/{lang}"


def build_header(lang, depth_prefix, wa_url):
    L = LANG_UI[lang]
    return f'''<header class="top"><div class="wrap bar">
<a class="logo" href="{depth_prefix}index.html" aria-label="WATAD"><img src="{depth_prefix}img/brand/watad-logo.webp" alt="WATAD — وتد" class="logo-img"></a>
<nav class="nav">
<a href="{depth_prefix}index.html">{L['home']}</a>
<a href="{depth_prefix}collections.html">{L['collections']}</a>
<a href="{depth_prefix}blog/index.html" aria-current="page">{L['blog']}</a>
<a href="{depth_prefix}about.html">{L['about']}</a>
<a href="{depth_prefix}contact.html">{L['contact']}</a>
</nav>
<div class="tools">
<a class="qbtn" href="{wa_url}">{L['want_quote']}</a>
<a class="wa-btn" href="{wa_url}" aria-label="WhatsApp">💬</a>
</div>
</div></header>'''


def build_footer(lang, depth_prefix, wa_url):
    L = LANG_UI[lang]
    return f'''<footer class="foot"><div class="wrap fg">
<div><a class="logo" href="{depth_prefix}index.html"><img src="{depth_prefix}img/brand/watad-logo.webp" alt="WATAD — وتد" class="logo-img"></a><p>{L['footer_tag']}</p></div>
<div><h3>{L['collections']}</h3><div class="flinks"><a href="{depth_prefix}collections.html">{L['collections']}</a><a href="{depth_prefix}blog/index.html">{L['blog']}</a></div></div>
<div><h3>{L['policies']}</h3><div class="flinks one"><a href="{depth_prefix}policy.html">{L['cancel_policy']}</a></div></div>
<div><h3>{L['contact']}</h3><p dir="ltr" class="ph"><a href="{wa_url}">+90 531 453 23 17</a></p><p>Istanbul, Türkiye</p></div>
</div><div class="wrap small">© 2026 WATAD</div></footer>'''


STYLE_BLOG = '''<style>
.blog-wrap{max-width:900px;margin:0 auto;padding:24px 20px 64px}
.blog-wrap .back{display:inline-block;margin-bottom:16px;color:var(--pri,#b8945a);text-decoration:none;font-weight:500}
.blog-wrap h1{font-size:32px;margin:8px 0 12px;line-height:1.3}
.blog-wrap .meta{color:#888;font-size:14px;margin-bottom:24px}
.blog-wrap .cover{width:100%;max-height:450px;object-fit:cover;border-radius:12px;margin:0 0 28px}
.blog-wrap h2{font-size:22px;margin:32px 0 14px;color:#2a2a2a}
.blog-wrap p,.blog-wrap li{line-height:1.8;font-size:16px;color:#333}
.blog-wrap ul,.blog-wrap ol{padding-inline-start:24px;margin:10px 0}
.blog-wrap li{margin-bottom:6px}
.blog-wrap a{color:#b8945a}
.blog-wrap .cta-box{background:#faf7f0;border-radius:12px;padding:20px;margin:32px 0;text-align:center}
.blog-wrap .cta-box a{display:inline-block;background:#25D366;color:#fff;padding:12px 24px;border-radius:999px;text-decoration:none;font-weight:600;margin-top:10px}
.blog-list{max-width:1100px;margin:0 auto;padding:24px 20px 64px}
.blog-list h1{font-size:30px;margin-bottom:24px}
.blog-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:20px}
.blog-card{background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 2px 8px rgba(0,0,0,.08);transition:transform .2s}
.blog-card:hover{transform:translateY(-4px)}
.blog-card img{width:100%;height:180px;object-fit:cover;display:block}
.blog-card .body{padding:16px}
.blog-card h3{font-size:17px;margin:0 0 8px;line-height:1.4}
.blog-card .excerpt{color:#666;font-size:14px;line-height:1.6;margin-bottom:10px}
.blog-card a.read{color:#b8945a;text-decoration:none;font-weight:600;font-size:14px}
</style>'''


def build_article(lang, art, depth_prefix="../"):
    L = LANG_UI[lang]
    data = art[lang]
    slug = art["slug"]
    lang_pfx = lang_prefix(lang)
    url = f"{BASE}{lang_pfx}/blog/{slug}.html"

    import urllib.parse
    wa_msg = f"{L['wa_ask']} — {url}"
    wa_url = f"https://wa.me/{WA_PHONE}?text={urllib.parse.quote(wa_msg)}"

    # Hreflang
    hreflangs = {
        l: f"{BASE}{lang_prefix(l)}/blog/{slug}.html"
        for l in ["ar", "en", "tr"]
    }
    hreflang_tags = "".join(
        f'<link rel="alternate" hreflang="{k}" href="{v}">' for k, v in hreflangs.items()
    ) + f'<link rel="alternate" hreflang="x-default" href="{hreflangs["ar"]}">'

    # Schema
    cover = art["cover"]
    article_schema = {
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "headline": data["title"],
        "image": [f"{BASE}/{cover}"],
        "datePublished": art["date"],
        "dateModified": art["date"],
        "author": {"@type": "Organization", "name": "WATAD"},
        "publisher": {"@type": "Organization", "name": "WATAD", "logo": {"@type": "ImageObject", "url": f"{BASE}/img/brand/watad-logo.webp"}},
        "description": data["excerpt"],
        "mainEntityOfPage": {"@type": "WebPage", "@id": url},
        "inLanguage": lang,
    }
    breadcrumb = {
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": L["home"], "item": f"{BASE}{lang_pfx}/"},
            {"@type": "ListItem", "position": 2, "name": L["blog"], "item": f"{BASE}{lang_pfx}/blog/index.html"},
            {"@type": "ListItem", "position": 3, "name": data["title"], "item": url},
        ],
    }

    # Body
    body_html = "\n".join(
        f"<p>{p}</p>" if not p.startswith("<") else p
        for p in data["body"]
    )

    html_out = f'''<!DOCTYPE html>
<html lang="{lang}" dir="{L['dir']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(data["title"])} | WATAD</title>
<meta name="description" content="{esc(data["excerpt"])}">
<link rel="canonical" href="{url}">
{hreflang_tags}
<meta property="og:type" content="article">
<meta property="og:site_name" content="WATAD">
<meta property="og:title" content="{esc(data["title"])}">
<meta property="og:description" content="{esc(data["excerpt"])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/{cover}">
<meta property="og:locale" content="{L['locale']}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0e0e0f">
<link rel="icon" href="{depth_prefix}img/favicon.ico" sizes="any">
<link rel="icon" href="{depth_prefix}img/brand/watad-icon-256.png" type="image/png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Urbanist:ital,wght@0,300..800;1,300..600&family=IBM+Plex+Sans+Arabic:wght@300;400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{depth_prefix}assets/style.css?v=20261213x1">
<script type="application/ld+json">{json.dumps(article_schema, ensure_ascii=False, separators=(",",":"))}</script>
<script type="application/ld+json">{json.dumps(breadcrumb, ensure_ascii=False, separators=(",",":"))}</script>
{STYLE_BLOG}
</head>
<body>
{build_header(lang, depth_prefix, wa_url)}
<main>
<article class="blog-wrap">
<a class="back" href="index.html">← {L['all_articles']}</a>
<h1>{esc(data["title"])}</h1>
<div class="meta">{L['published']} {art["date"]}</div>
<img src="{depth_prefix}{cover}" alt="{esc(data['title'])}" class="cover" loading="eager">
{body_html}
<div class="cta-box">
<p><strong>{L['wa_ask']}</strong></p>
<a href="{wa_url}">{L['share_wa']}</a>
</div>
</article>
</main>
{build_footer(lang, depth_prefix, wa_url)}
</body></html>'''
    return html_out


def build_index(lang, depth_prefix="../"):
    L = LANG_UI[lang]
    lang_pfx = lang_prefix(lang)
    url = f"{BASE}{lang_pfx}/blog/index.html"

    import urllib.parse
    wa_url = f"https://wa.me/{WA_PHONE}"

    hreflangs = {
        l: f"{BASE}{lang_prefix(l)}/blog/index.html"
        for l in ["ar", "en", "tr"]
    }
    hreflang_tags = "".join(
        f'<link rel="alternate" hreflang="{k}" href="{v}">' for k, v in hreflangs.items()
    ) + f'<link rel="alternate" hreflang="x-default" href="{hreflangs["ar"]}">'

    cards = ""
    for art in ARTICLES:
        data = art[lang]
        slug = art["slug"]
        cards += f'''<article class="blog-card">
<a href="{slug}.html"><img src="{depth_prefix}{art["cover"]}" alt="{esc(data["title"])}" loading="lazy"></a>
<div class="body">
<h3><a href="{slug}.html" style="color:inherit;text-decoration:none">{esc(data["title"])}</a></h3>
<p class="excerpt">{esc(data["excerpt"])}</p>
<a class="read" href="{slug}.html">{L['read_more']}</a>
</div>
</article>'''

    page_title = {
        "ar": "المدونة | وتد — أثاث معدني فاخر",
        "en": "Blog | WATAD — Luxury Metal Furniture",
        "tr": "Blog | WATAD — Lüks Metal Mobilya",
    }[lang]
    page_desc = {
        "ar": "مقالات ونصائح عن اختيار الأثاث المعدني الفاخر، العناية به، واتجاهات التصميم.",
        "en": "Articles and tips on choosing luxury metal furniture, caring for it, and design trends.",
        "tr": "Lüks metal mobilya seçimi, bakımı ve tasarım trendleri hakkında makaleler ve ipuçları.",
    }[lang]

    html_out = f'''<!DOCTYPE html>
<html lang="{lang}" dir="{L['dir']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(page_title)}</title>
<meta name="description" content="{esc(page_desc)}">
<link rel="canonical" href="{url}">
{hreflang_tags}
<meta property="og:type" content="website">
<meta property="og:site_name" content="WATAD">
<meta property="og:title" content="{esc(page_title)}">
<meta property="og:description" content="{esc(page_desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/img/og.jpg">
<meta property="og:locale" content="{L['locale']}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0e0e0f">
<link rel="icon" href="{depth_prefix}img/favicon.ico" sizes="any">
<link rel="icon" href="{depth_prefix}img/brand/watad-icon-256.png" type="image/png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Urbanist:ital,wght@0,300..800;1,300..600&family=IBM+Plex+Sans+Arabic:wght@300;400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{depth_prefix}assets/style.css?v=20261213x1">
{STYLE_BLOG}
</head>
<body>
{build_header(lang, depth_prefix, wa_url)}
<main>
<section class="blog-list">
<h1>{L['blog']}</h1>
<div class="blog-grid">
{cards}
</div>
</section>
</main>
{build_footer(lang, depth_prefix, wa_url)}
</body></html>'''
    return html_out


def update_sitemap_blog():
    sm = ROOT / "sitemap.xml"
    text = sm.read_text(encoding="utf-8")
    MARK_BEGIN = "<!--blog:start-->"
    MARK_END = "<!--blog:end-->"
    text = re.sub(re.escape(MARK_BEGIN) + r".*?" + re.escape(MARK_END), "", text, flags=re.DOTALL)
    parts = [MARK_BEGIN]
    # Blog index × 3 langs
    for lang in ["ar", "tr", "en"]:
        loc = f"{BASE}{lang_prefix(lang)}/blog/index.html"
        parts.append(
            f'<url><loc>{loc}</loc>'
            + "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{BASE}{lang_prefix(l)}/blog/index.html"/>' for l in ["ar","en","tr"])
            + '</url>'
        )
    # Each article × 3 langs
    for art in ARTICLES:
        slug = art["slug"]
        for lang in ["ar", "tr", "en"]:
            loc = f"{BASE}{lang_prefix(lang)}/blog/{slug}.html"
            alts = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{BASE}{lang_prefix(l)}/blog/{slug}.html"/>' for l in ["ar","en","tr"])
            parts.append(f'<url><loc>{loc}</loc>{alts}</url>')
    parts.append(MARK_END)
    block = "".join(parts)
    text = text.replace("</urlset>", block + "</urlset>")
    sm.write_text(text, encoding="utf-8")
    print(f"sitemap.xml: +{len(ARTICLES)*3 + 3} blog URLs")


def main():
    count = 0
    for lang in ["ar", "en", "tr"]:
        base_dir = ROOT if lang == "ar" else ROOT / lang
        blog_dir = base_dir / "blog"
        blog_dir.mkdir(exist_ok=True)
        # index
        (blog_dir / "index.html").write_text(build_index(lang), encoding="utf-8")
        count += 1
        # articles
        for art in ARTICLES:
            (blog_dir / f"{art['slug']}.html").write_text(build_article(lang, art), encoding="utf-8")
            count += 1
    update_sitemap_blog()
    print(f"Generated {count} blog pages ({len(ARTICLES)} articles × 3 langs + 3 indexes)")


if __name__ == "__main__":
    main()
