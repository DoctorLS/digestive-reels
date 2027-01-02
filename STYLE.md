# Stili i videove – @digestive.explained

Shembulli kryesor: videoja për Helikobakter pilorin (shumë shikime në Instagram).

## Struktura e tekstit (voiceover, ElevenLabs George, eleven_v4)
1. Hook në vetën e dytë: "rrezik i fshehtë" që frikëson pak (2–3 sekonda).
2. Çka është.
3. Si e merr / pse ndodh.
4. Çka bën në trup.
5. Simptomat, edhe që shumica nuk ndiejnë asgjë.
6. Çka ndodh nëse nuk trajtohet.
7. Si zbulohet (teste konkrete).
8. Si trajtohet (konkret, praktik, sipas udhëzimeve).
9. Këshilla: çka të shmangësh.
10. Kontrolli pas trajtimit / kur të shkosh te mjeku.
11. CTA: "Dikush në familjen tënde …? Dërgoja këtë video."

Paragrafë të shkurtër (1–2 fjali), gjuhë e thjeshtë, flet me "ti". Gjatësia 55–80 s.

## Teksti referencë (H. pylori)
Ky bakter mund të jetojë në stomakun tënd për vite… dhe ti nuk e di.
Quhet Helikobakter pilori. Shumë njerëz e marrin që në fëmijëri: nga uji, ushqimi, ose nga goja e dikujt tjetër.
Fshihet nën shtresën mbrojtëse të stomakut dhe e dëmton ngadalë.
Shumica nuk ndiejnë asgjë. Të tjerët kanë djegie ose dhimbje në pjesën e sipërme të barkut, fryrje, të përziera.
Nëse nuk trajtohet, mund të shkaktojë plagë në stomak, plagë që rrjedhin gjak, dhe rrallë, kancer të stomakut.
Si zbulohet bakteri? Me test fryme, me test të jashtëqitjes, ose gjatë gastroskopisë.
Terapia: kombinim antibiotikësh me një ilaç për acidin, për 10–14 ditë.
Mos pi alkool gjatë terapisë. Mos e ndërprit para kohe, dhe mos merr antibiotikë vetë.
Katër deri gjashtë javë pas trajtimit, testohu përsëri.
Dikush në familjen tënde ankohet shpesh për stomakun? Dërgoja këtë video.

## Pamja
Sfond i errët, titra fjalë për fjalë: e verdhë = fjalë kyçe, e kuqe = rrezik, e gjelbër = zgjidhje.
Skena e parë me sfond të kuq dhe "KUJDES!". Në fund: @digestive.explained + disclaimer.

## Pamja vizuale (sipas videos H. pylori – shih reference/hpylori_contact_sheet.png)
- Sfond blu i errët (navy) me vinjetë; skena e hook-ut me nuancë të kuqe.
- Ilustrime mjekësore të sheshta, të detajuara (organe, shtresat e murit, bakteret, trup njeriu me etiketa), një ilustrim për çdo fjali.
- Titra Inter Bold, me shkronja normale (jo KAPITALE), pa kontur, me hije të lehtë; fjalët kyçe me ngjyra:
  *portokalli* = fjalë kyçe, ~bruz~ = emra/terma, !e kuqe! = rrezik, +e gjelbër+ = trajtim/zgjidhje, ^blu^ = teste.
- Karta (ikonë + tekst) për teste, rregulla ("pa alkool", "mos e ndërprit"), numra të mëdhenj ("10 ditë", "4–6 javë"), orari i ditës.
- Fundi: ikona e dërgimit + "Dërgoja dikujt" + @digestive.explained.

## Mësime nga statistikat (H. pylori: 12.9k shikime/20h, 93 ruajtje, 41 ndjekës, skip rate 56,7%, shikim mesatar 18 s)
- Kuadri i parë NUK duhet të jetë i zi: figura dhe teksti duhet të duken që nga sekonda 0 (pa fade-in).
- Informacioni më i vlefshëm brenda 20 sekondave të para; gjatësia 45–60 s.
- Detajet praktike (testet, terapia, ditët) sjellin ruajtje – mbaji.
- Në fund dhe në përshkrim: një pyetje për koment.

## Gjuha
- Përdor fjalë që kuptohen në Kosovë: "djegie stomaku" / "thartirë", jo "urth".

## Hook-u (dhjetor 2026)
- "KUJDES!" vetëm për tema vërtet të rrezikshme (kancer, gjakderdhje, urgjenca).
- Për temat tjera fjala e madhe në ekran ndryshon sipas temës: një numër ("1 NË 3"), ose një pyetje që zgjon kureshtje ("ANALIZAT NORMALE?", "PA SIMPTOMA?").

## Animacionet (dhjetor 2026)
- tools/make_reel.py tani i ngre ilustrimet nga sfondi automatikisht: hije e butë, shkëlqim i lehtë, hyrje e butë (zoom + ngritje), lëvizje e ngadaltë e kamerës dhe drita/bokeh që lëvizin në sfond. Vendos "flat": true në një skenë vetëm nëse kjo prish diçka.
- Lloje të reja: "liver" (mëlçi me hije, pika yndyre të animuara, stage healthy|fat|inflamed|cirrhosis, labels) dhe "people" (ikona njerëzish, p.sh. 1 në 3). Hook-u pranon art "liver".
- Lloje të reja (tools/visuals_extra.py): "pills" (karta ilaçesh: kapsulë/tabletë/pen/qese me emrin gjenerik në të gjelbër), "villi" (vilet e zorrës së hollë, atrophy 0..1, gluten, qeliza imune, rigjenerim), "artcards" (ilustrim sipër + karta poshtë), "bigicons", "versus" (krahasim në dy kolona), liver me "stages" dhe "probe" (ekografi); hook art "bread" dhe "villi".
- Voiceover: tools/process_vo.py shkurton pauzat dhe e përshtat zërin në ≤58 s (pa ndryshuar zërin); tools/build_script.py ndërton skriptin nga plani (scripts/plans/) me kohët e fjalëve.
- Ilustrimet duhet të jenë të mëdha (zënë 50–60% të gjerësisë), me etiketa dhe me diçka që lëviz në çdo skenë.

## Ilaçet (dhjetor 2026)
- Çdo video shpjegon edhe ilaçet që përdoren për këtë sëmundje: grupi i ilaçit dhe substanca aktive (emri gjenerik, p.sh. "pantoprazol", "omeprazol"), çfarë bën, sa zgjat zakonisht terapia, efektet anësore më të rëndësishme dhe çka duhet shmangur gjatë terapisë.
- Vetëm sipas udhëzimeve aktuale (guidelines). Pa reklama për marka; një emër tregtar vetëm kur është i vetmi preparat i njohur (si te H. pylori).
- Gjithmonë: "vetëm me rekomandim të mjekut" – mos merr ilaçe vetë, mos e ndërprit terapinë vetë.
- Nëse nuk ka ilaç standard (p.sh. mëlçia e yndyrshme në fazë të hershme), thuaje ndershëm: trajtimi kryesor është ndryshimi i stilit të jetesës, dhe ilaçet jepen vetëm në raste të caktuara nga specialisti.
- Lloje të reja (tools/visuals_gi.py, reels 06–07): "rectum" (rektumi + kanali anal: hemorroide që fryhen, pika gjaku, lidhje me gomë, polip me gjak të errët; hook art "rectum"), "bloodtypes" (tri pika gjaku: e kuqe / e errët / e zezë si katran + shenjë URGJENCA), "polypseq" (polip i vogël → polip i madh → kancer, ≈ 10 vjet), "fit" (testi FIT me xhamin zmadhues dhe rezultat pozitiv), "icongrid" (rrjetë me ikona të mëdha); ilaç "cream" (tub kremi); ikona cig, sausage, glove, fit, alarm.
- Kur ElevenLabs nuk jep kohët e fjalëve: tools/align_vo.py (faster-whisper + teksti i skriptit, kufijtë e paragrafëve te pauzat) → pastaj tools/process_vo.py.
- Kontrollo voiceover-in me transkriptim para renderit: eleven_v4 ndonjëherë përsërit fjali ose humb paragrafë (ndodhi te 07).
- Lloje të reja (tools/visuals_upper.py, reels 08–09): "stomach" (stomak me hije: acid, shtresa mbrojtëse shield/weak, plagë ulcer + bleed, tableta që bien pills, gastroskop scope, calm = efekti i pantoprazolit) dhe "gallbladder" (mëlçi + tëmth + rrugët biliare + duoden + pankreas: gurë, rrjedhja e lëngut bile, gur që bllokon block, inflamed, probe = ekografi, lap = laparoskopi, badge); hook art "stomach" dhe "gallbladder" (opsione me "art_opts"); ikona burger, woman, eye.
- tools/retime_words.py: kohët e fjalëve kur align_vo.py jep fjalë të ngjeshura në një çast (ndodhi te 09): mban fillimet e paragrafëve dhe i shpërndan fjalët sipas karaktereve mbi të folurën e njohur nga whisper.
- eleven_v4 përsëriti hook-un te 08: kontrollo gjithmonë me transkriptim; pjesët e përsëritura/tepër priten me ffmpeg (audio/NN_slug_vo_cut.mp3) dhe teksti në scripts/narration/NN_slug.txt përshtatet. Mbaje tekstin ≤ ~1000 karaktere që tempo të mbetet ≤ 1.15.
- Lloje të reja (tools/visuals_lower.py, reels 13–14): "virusliver" (mëlçi + viruse me gjemba që hyjnë dhe ngjiten, vessel = enë gjaku me rruaza dhe viruse, cure_t = viruset zhduken + shkëlqim i gjelbër, badge), "labtest" (epruvetë gjaku që mbushet + xham zmadhues: rruaza, antitrupa Y që lidhen me virusin ab_t, numërimi i virusit rna_t, karta poshtë), "diverticula" (zorrë e trashë me xhepa që dalin, inflamed + inflame_t, perf_t = çarje/absces, pressure_t, fiber, etiketa me "pouch"), "pouchwall" (prerje e murit: mukoza del nëpër muskul, presion, inflamacion, çarje + absces); hook art "virusliver" dhe "diverticula"; ikona bloodbag, tattoo, razor, toothbrush, virus, ct, broccoli, nuts, tools.
- Kur fjala e parë e një paragrafi nuk kapet mirë nga align_vo.py, korrigjo fillimin e paragrafit në audio/words/NN.json (te silencedetect) dhe nise përsëri retime_words.py (ndodhi te 13).
