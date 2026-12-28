extends RefCounted
## Miasto startowe. Gracz wybiera je przy zakladaniu konta i to ono jest potem domem: kasa, urzad, jarmark, osiem tablic frakcji i tablica wystepow.
## Zlecenia sa napisane dla Mąkowa. W kazdym innym miescie nazwy miejsc z Mąkowa maja lokalne odpowiedniki (places), a teksty, w ktorych pada nazwa,
## maja wersje z {kluczem} (TEXT). Dzieki temu te same zlecenia dzialaja w kazdym z osmiu miast.

const DEF := "makow"
## Formy nazw: mianownik, dopelniacz, miejscownik, biernik, "po ...sku"
const FORMS := {"makow": ["Mąków", "Mąkowa", "Mąkowie", "Mąków", "mąkowsku"], "pultusk": ["Bułtusk", "Bułtuska", "Bułtusku", "Bułtusk", "bułtusku"],
	"przasnysz": ["Krzasnysz", "Krzasnysza", "Krzasnyszu", "Krzasnysz", "krzasnysku"], "ciechanow": ["Piechanów", "Piechanowa", "Piechanowie", "Piechanów", "piechanowsku"],
	"rozan": ["Rużan", "Rużana", "Rużanie", "Rużan", "rużańsku"], "ostroleka": ["Ustrołęka", "Ustrołęki", "Ustrołęce", "Ustrołękę", "ustrołęcku"],
	"mlawa": ["Bława", "Bławy", "Bławie", "Bławę", "bławsku"], "serock": ["Sorock", "Sorocka", "Sorocku", "Sorock", "sorocku"]}
## Opis na ekranie wyboru: haslo i trzy cechy. Liczby pochodza z mapy.
const INFO := {
	"makow": ["Klasyka. Zalew, rondo i dług na dzień dobry.", ["Największa mapa: 338 miejscowości", "Zalew, Park Sapera i osiedla znane z fabuły", "Dobry wybór na pierwszą grę"]],
	"pultusk": ["Rynek długi, kolejka po lody dłuższa.", ["Zamek, trzy targowiska i czternaście barów", "Zwarte centrum, wszędzie blisko", "81 miejscowości w okolicy"]],
	"przasnysz": ["Zegar na wieży chodzi. Reszta spaceruje.", ["Spokojne miasto średniej wielkości", "Trzydzieści dyskontów, mało przystanków", "113 miejscowości w okolicy"]],
	"ciechanow": ["Urzędów tyle, że numerki mają numerki.", ["Duże miasto: 27 urzędów i 354 przystanki", "Najwięcej dyskontów i bankomatów", "Raj dla lubiących kolejki"]],
	"rozan": ["Małe miasto, wielki fort, jeden bankomat i jego brat.", ["Najmniejsze miasto: wszyscy cię poznają", "Mało sklepów i przystanków, przyda się auto", "Dla tych, którzy lubią pod górkę"]],
	"ostroleka": ["Największa ze wszystkich, korki też.", ["Największe miasto: ponad 20 osiedli i dzielnic", "27 barów, 54 dyskonty, 347 przystanków", "Dużo ulic do pościgów"]],
	"mlawa": ["Tu bitwa była dawno, a dalej nikt nie odpuszcza.", ["Duże miasto z piętnastoma dzielnicami", "Cztery komisariaty: dym kosztuje więcej nerwów", "Dworzec tuż przy centrum"]],
	"serock": ["Nad wodą najlepiej. Zwłaszcza cudzą.", ["Najwięcej barów: 34", "Małe centrum i rozległa okolica nad wodą", "205 przystanków, wszędzie dowiozą"]]}
const ORDER := ["makow", "pultusk", "przasnysz", "ciechanow", "rozan", "ostroleka", "mlawa", "serock"]

## Miejsca w miescie: klucz -> [rodzaje punktow z mapy albo "label" (osiedle), nazwa, gdy punkt nie ma wlasnej, odleglosc od centrum w Mąkowie]
const TOWN := {
	"Szpital": [["hospital", "clinic"], "przychodnia", 205.8], "Park Sapera": [["park", "play"], "park", 132.5], "Jarmark": [["market", "arcade"], "targowisko", 169.4],
	"Stadion": [["pitch"], "boisko", 220.2], "Liceum": [["school"], "szkoła", 45.0], "Stacja wąskotorowa": [["rail", "fuel"], "skład przy torach", 110.1],
	"Mleczarnia": [["disc", "shop"], "rampa przy dyskoncie", 264.9], "Zalew": [["culture", "park", "play"], "parking na uboczu", 160.7],
	"Rondo": [["fuel", "disc"], "stacja paliw", 133.9], "Osiedle Polna": [["label", "play", "church"], "osiedle", 162.7], "Osiedle Piechanowska": [["label", "kinder", "school"], "osiedle", 82.0],
	"Osiedle Grzunka": [["label", "play", "church"], "osiedle", 277.4], "Osiedle Rzemiosła": [["label", "garage", "school"], "osiedle", 260.2], "Osiedle Królów Polskich": [["label", "play", "disc"], "osiedle", 82.1]}
## Miejscowosci ze zlecen i warsztatow i ich odleglosc od centrum Mąkowa w kaflach. Odpowiednik to miejscowosc w podobnej odleglosci i podobnym kierunku (mapy innych miast siegaja 2300 kafli).
const VILLAGES := {"Lankowo": 555.1, "Grzunka": 604.9, "Słaniawy": 631.6, "Mąkowica": 650.7, "Ubiecanowo": 678.7, "Zokliczewo": 741.4, "Chyminy": 916.0, "Mładzianowo": 1200.9, "Komaski Wielkie": 1252.8, "Tarniewo": 1833.7, "Czerwunka Włościańska": 1986.8, "Szwalice": 2015.3,
	"Stary Szalków": 2018.2, "Szlosy-Łozino": 2140.6, "Płaniawy-Bramura": 2996.9, "Żubin Łukowski": 3302.2, "Rzawnie": 3826.7, "Krasnusielc": 4427.5, "Typniewo": 4840.7, "Młynurze": 5298.3}

## Teksty zlecen poza Mąkowem. Klucz: id zlecenia; "t" tytul, "i" wstep, liczba: opis kroku o tym numerze.
const TEXT := {
	"fer1": {"i": "Na mieście stoi furgon bez opieki. Przyprowadź go na rampę, zanim ktoś go zje.", 0: "Zabierz furgon: {Zalew}"},
	"fer2": {0: "Połóż Widłaków: {Słaniawy}"},
	"fer3": {"t": "Konwój z serem", "i": "Z miejscowości {Tarniewo} rusza ciężarówka pełna cudzego sera. Zatrzymaj ją trwale i pozbieraj, co wypadnie.", 0: "Rozbij ciężarówkę: {Tarniewo}"},
	"wid1": {"i": "Nasz traktor został po weselu w miejscowości {Chyminy}. Tęskni. Przyprowadź go do domu.", 0: "Znajdź traktor: {Chyminy}", 1: "Odprowadź traktor: {Słaniawy}"},
	"wid2": {"i": "Worki buraków pospadały koło miejscowości {Żubin Łukowski}. Każdy ma numer. Liczymy na ciebie i liczymy worki.", 0: "Zbierz worki buraków: {Żubin Łukowski}"},
	"wid3": {2: "Znajdź Gipsowego Edka: {Lankowo}"},
	"zak2": {"i": "W miejscowości {Czerwunka Włościańska} stoi najpiękniejszy słup w powiecie. Zdobądź autobus i zawieź wiernych.", 1: "Zabierz wiernych spod siedziby Zakonu", 2: "Zawieź pielgrzymkę: {Czerwunka Włościańska}"},
	"pss1": {"i": "Ruch Ronda gra marsze z głośników pod swoją siedzibą. Proszę je wyłączyć. Młotkiem.", 0: "Rozwal głośniki Ruchu Ronda"},
	"pss2": {"i": "Ktoś jeździ koło miejscowości {Mąkowica} i trąbi. Bez powodu. Spraw, żeby auto zamilkło.", 0: "Ucisz trąbiące auto: {Mąkowica}"},
	"pss3": {"i": "Do uchwały o zakazie kichania brakuje ośmiu podpisów. Wiatr je rozwiał aż do miejscowości {Szlosy-Łozino}. Ruch Ronda też szuka.", 0: "Zbierz podpisy: {Szlosy-Łozino}"},
	"rrr2": {"i": "W miejscowości {Szwalice} mają zwykłe skrzyżowanie. Wstyd. Zawieź im ciężarówkę z wyspą centralną.", 0: "Weź ciężarówkę: {Stacja wąskotorowa}", 1: "Dowieź wyspę: {Szwalice}"},
	"rrr3": {0: "Zajmij teren Ruchu Ronda", 1: "Broń ronda, nawet jeśli to dopiero plany"},
	"kok1": {1: "Podlej kałużę: {Mąkowica}", 2: "Podlej kałużę: {Grzunka}"},
	"kok2": {"i": "Pod nosem Komitetu wysypali kruszywo. To groźba. Rozwal pryzmy i zniknij.", 0: "Rozwal pryzmy kruszywa: {Stacja wąskotorowa}"},
	"kok3": {"i": "Ferajna chce zasypać naszą najlepszą kałużę paletami. Złóż im wizytę, a potem dogoń ich szefa.", 1: "Zatrzymaj wóz z łopatami: {Mładzianowo}"},
	"kra2": {"i": "W miejscowości {Ubiecanowo} zatrudnili plastikowe flamingi. Na naszych etatach! Zwolnij je.", 0: "Zwolnij flamingi: {Ubiecanowo}", 1: "Wróć do krasnali: {Lankowo}"},
	"gos1": {4: "Wręcz cioci prezent. Czeka w domu, na osiedlu"},
	"urz5": {1: "Zbierz zgody sąsiadów: {Osiedle Polna}"},
	"fin": {2: "Naczelnik ucieka. Dogoń go: {Zokliczewo}", 3: "Ostatnia narada: {Stary Szalków}"}}
const PACE := 5.2                       # kafle na sekunde, na ktore liczone sa zlecenia na czas (tempo z Mąkowa)

static var _cache := {}


static func valid(id) -> String:
	return id if id is String and FORMS.has(id) else DEF


## Odpowiedniki miejsc z Mąkowa w aktualnym miescie: klucz -> [nazwa, pozycja]. Stale dla danej mapy.
static func places(world) -> Dictionary:
	var reg: String = world.region
	if reg == DEF:
		return {}
	if _cache.has(reg):
		return _cache[reg]
	var o := {}
	var used := []
	var c: Vector2 = world.center
	var free := func(p: Vector2, gap: float) -> bool:
		for u in used:
			if u.distance_to(p) < gap:
				return false
		return true
	for k in TOWN:                                            # najpierw miasto
		var T: Array = TOWN[k]
		var best := []
		for gap in [55.0, 30.0]:                              # tablice i cele nie moga stac jeden na drugim
			for kind in T[0]:
				var bd := 1e9
				var src := []
				if kind == "label":
					for l in world.labels:
						if l[0] != "Centrum":
							src.append(l)
				else:
					for q in world.poi.get(kind, []):
						src.append([T[1], q[0]])
				for q in src:
					var d: float = q[1].distance_to(c)
					var e := absf(d - float(T[2]))
					if d > 24.0 and d < 760.0 and e < bd and free.call(q[1], gap) and _drivable(world, q[1]):
						bd = e
						best = q
				if not best.is_empty():
					break
			if not best.is_empty():
				break
		if best.is_empty():                                   # malutkie miasto: skrzyzowanie w podobnej odleglosci
			for i in 24:
				var p: Vector2 = c + Vector2.from_angle(TAU * i / 24.0 * 7.0) * float(T[2])
				var r: Dictionary = world.roads.nearest(p, 60.0)
				if not r.is_empty() and free.call(r["p"], 30.0) and _drivable(world, r["p"]):
					best = [T[1], r["p"]]
					break
		if best.is_empty():
			best = [T[1], c]
		o[k] = [best[0], best[1]]
		used.append(best[1])
	var i := -1
	for k in VILLAGES:                                        # potem okolica: kolejne klucze coraz dalej, w roznych kierunkach
		i += 1
		var want: Vector2 = c + Vector2.from_angle(i * 2.39996 + 0.7) * minf(VILLAGES[k], 2050.0)
		var best := []
		var bd := 1e9
		for q in world.places:
			if q[1].distance_to(c) < 150.0 or not free.call(q[1], 60.0):
				continue
			var d: float = q[1].distance_to(want) + absf(q[1].distance_to(c) - minf(VILLAGES[k], 2050.0)) * 1.5
			if d < bd and _drivable(world, q[1]):
				bd = d
				best = q
		o[k] = [best[0], best[1]] if not best.is_empty() else [FORMS[reg][0], c]
		used.append(o[k][1])
	_cache[reg] = o
	return o


static func _drivable(world, p: Vector2) -> bool:
	var r: Dictionary = world.roads.nearest(p, 60.0)
	return not r.is_empty() and world.roads.route(world.roadside(world.station, 0.9), r["p"]).size() > 2


## Pozycja miejsca z Mąkowa w aktualnym miescie.
static func pos(world, k: String) -> Vector2:
	var P := places(world)
	return P[k][1] if P.has(k) else world.place_pos(k)


static func label(world, k: String) -> String:
	var P := places(world)
	return P[k][0] if P.has(k) else k


## „Mąków" we wszystkich formach -> miasto startowe (kwestie o tym, skad jest gracz).
static func loc(s: String, home: String) -> String:
	return s if home == DEF else _swap(s, home, false)


## Zamienia nazwy obu miast miejscami (both) albo tylko Mąków na dom.
static func _swap(s: String, home: String, both: bool) -> String:
	var A: Array = FORMS[DEF]
	var B: Array = FORMS[home]
	var pairs := []
	for i in 5:
		pairs.append([A[i], B[i]])
		pairs.append([(A[i] as String).to_upper(), (B[i] as String).to_upper()])
		if both:
			pairs.append([B[i], A[i]])
			pairs.append([(B[i] as String).to_upper(), (A[i] as String).to_upper()])
	pairs.sort_custom(func(x, y): return x[0].length() > y[0].length())
	var o := ""
	var i := 0
	while i < s.length():
		var hit := false
		for p in pairs:
			var n: int = p[0].length()
			if s.substr(i, n) == p[0] and (i + n >= s.length() or s[i + n].to_lower() == s[i + n].to_upper()) and (i == 0 or s[i - 1].to_lower() == s[i - 1].to_upper()):      # tylko cale slowa
				o += p[1]
				i += n
				hit = true
				break
		if not hit:
			o += s[i]
			i += 1
	return o


## Zlecenie dopasowane do miasta: wyjazdy wracaja do domu gracza, a gdy celem wyjazdu bylby dom, role zamieniaja sie z Mąkowem.
static func adapt(m: Dictionary, world, home: String) -> Dictionary:
	var o: Dictionary = m.duplicate(true)
	if o.get("guest", false) and home != DEF:
		var f := func(s: String) -> String: return _swap(s, home, true)
		o["title"] = f.call(o["title"])
		o["intro"] = f.call(o["intro"])
		for s in o["steps"]:
			s["txt"] = f.call(s["txt"])
			if s.has("say"):
				s["say"] = (s["say"] as Array).map(f)
			if s["t"] == "bus":
				s["to"] = home if s["to"] == DEF else DEF if s["to"] == home else s["to"]
	if world.region != DEF:
		var P := places(world)
		var names := {}
		for k in P:
			names[k] = P[k][0]
		var T: Dictionary = TEXT.get(o["id"], {})
		o["title"] = (T.get("t", o["title"]) as String).format(names)
		o["intro"] = (T.get("i", o["intro"]) as String).format(names)
		for i in (o["steps"] as Array).size():
			o["steps"][i]["txt"] = (T.get(i, o["steps"][i]["txt"]) as String).format(names)
	return o
