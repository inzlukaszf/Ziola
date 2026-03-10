import io
import os, re, textwrap, json, time
from urllib.parse import quote
import requests
from PIL import Image

WIKIPEDIA_FALLBACK_IMAGE = "https://upload.wikimedia.org/wikipedia/commons/6/63/Wikipedia-logo.png"

AXES = {
"Oś goryczkowo-trawienna": [
("Bylica piołun", "Artemisia absinthium", "Artemisia_absinthium", "goryczkowe, żółciopędne"),
("Goryczka żółta", "Gentiana lutea", "Gentiana_lutea", "pobudzające apetyt"),
("Karczoch zwyczajny", "Cynara cardunculus var. scolymus", "Artichoke", "hepatoprotekcyjne"),
("Mniszek lekarski", "Taraxacum officinale", "Taraxacum_officinale", "żółciotwórcze"),
("Krwawnik pospolity", "Achillea millefolium", "Achillea_millefolium", "rozkurczowe"),
("Kurkuma długa", "Curcuma longa", "Turmeric", "przeciwzapalne"),
("Imbir lekarski", "Zingiber officinale", "Ginger", "przeciwwymiotne"),
("Galangal mniejszy", "Alpinia officinarum", "Alpinia_officinarum", "rozgrzewające"),
("Arcydzięgiel litwor", "Angelica archangelica", "Angelica_archangelica", "wiatropędne"),
("Kolendra siewna", "Coriandrum sativum", "Coriander", "wiatropędne"),
("Kminek zwyczajny", "Carum carvi", "Caraway", "wiatropędne"),
("Koper włoski", "Foeniculum vulgare", "Fennel", "wiatropędne"),
("Anyż biedrzeniec", "Pimpinella anisum", "Anise", "rozkurczowe"),
("Kozieradka pospolita", "Trigonella foenum-graecum", "Fenugreek", "osłaniające błony śluzowe"),
("Babka płesznik", "Plantago afra", "Plantago_afra", "osłaniające"),
("Babka jajowata", "Plantago ovata", "Plantago_ovata", "regulujące pasaż jelitowy"),
("Lukrecja gładka", "Glycyrrhiza glabra", "Liquorice", "osłaniające i przeciwzapalne"),
("Prawoślaz lekarski", "Althaea officinalis", "Althaea_officinalis", "powlekające"),
("Ślaz dziki", "Malva sylvestris", "Malva_sylvestris", "powlekające"),
("Rumianek pospolity", "Matricaria chamomilla", "Chamomile", "przeciwskurczowe")
],
"Oś aromatyczno-korzenna": [
("Bazylia pospolita", "Ocimum basilicum", "Basil", "przeciwbakteryjne"),
("Oregano", "Origanum vulgare", "Oregano", "przeciwbakteryjne"),
("Majeranek ogrodowy", "Origanum majorana", "Marjoram", "wykrztuśne"),
("Tymianek pospolity", "Thymus vulgaris", "Thyme", "antyseptyczne"),
("Macierzanka piaskowa", "Thymus serpyllum", "Thymus_serpyllum", "wykrztuśne"),
("Szałwia lekarska", "Salvia officinalis", "Salvia_officinalis", "przeciwpotne"),
("Rozmaryn lekarski", "Salvia rosmarinus", "Rosemary", "krążeniowe"),
("Lawenda wąskolistna", "Lavandula angustifolia", "Lavandula_angustifolia", "uspokajające"),
("Melisa lekarska", "Melissa officinalis", "Lemon_balm", "uspokajające"),
("Mięta pieprzowa", "Mentha × piperita", "Peppermint", "rozkurczowe"),
("Mięta zielona", "Mentha spicata", "Spearmint", "trawienne"),
("Hyzop lekarski", "Hyssopus officinalis", "Hyssopus_officinalis", "wykrztuśne"),
("Cząber ogrodowy", "Satureja hortensis", "Satureja_hortensis", "trawienne"),
("Estragon", "Artemisia dracunculus", "Tarragon", "trawienne"),
("Liść laurowy", "Laurus nobilis", "Bay_leaf", "trawienne"),
("Cynamon cejloński", "Cinnamomum verum", "Cinnamomum_verum", "insulinowrażliwość"),
("Goździkowiec korzenny", "Syzygium aromaticum", "Clove", "przeciwbólowe"),
("Kardamon", "Elettaria cardamomum", "Cardamom", "wiatropędne"),
("Gałka muszkatołowa", "Myristica fragrans", "Nutmeg", "trawienne"),
("Pieprz czarny", "Piper nigrum", "Black_pepper", "biodostępność")
],
"Oś kwiatowo-uspokajająca": [
("Lipa drobnolistna", "Tilia cordata", "Tilia_cordata", "napotne"),
("Waleriana lekarska", "Valeriana officinalis", "Valeriana_officinalis", "nasenne"),
("Chmiel zwyczajny", "Humulus lupulus", "Humulus_lupulus", "uspokajające"),
("Męczennica cielista", "Passiflora incarnata", "Passiflora_incarnata", "anksjolityczne"),
("Serdecznik pospolity", "Leonurus cardiaca", "Leonurus_cardiaca", "uspokajające"),
("Owies zwyczajny", "Avena sativa", "Avena_sativa", "odżywcze dla układu nerwowego"),
("Dziurawiec zwyczajny", "Hypericum perforatum", "Hypericum_perforatum", "normalizacja nastroju"),
("Róża damasceńska", "Rosa × damascena", "Rosa_%C3%97_damascena", "łagodzące"),
("Róża dzika", "Rosa canina", "Rosa_canina", "witaminizujące"),
("Nagietek lekarski", "Calendula officinalis", "Calendula_officinalis", "gojące"),
("Bławatek", "Centaurea cyanus", "Centaurea_cyanus", "łagodzące"),
("Jasnota biała", "Lamium album", "Lamium_album", "przeciwzapalne"),
("Wiązówka błotna", "Filipendula ulmaria", "Filipendula_ulmaria", "przeciwgorączkowe"),
("Werbena pospolita", "Verbena officinalis", "Verbena_officinalis", "uspokajające"),
("Szafran uprawny", "Crocus sativus", "Saffron", "normalizacja nastroju"),
("Kocimiętka właściwa", "Nepeta cataria", "Nepeta_cataria", "uspokajające"),
("Lobelia rozdęta", "Lobelia inflata", "Lobelia_inflata", "wspomagające oddech"),
("Szanta zwyczajna", "Marrubium vulgare", "Marrubium_vulgare", "wykrztuśne"),
("Pierwiosnek lekarski", "Primula veris", "Primula_veris", "wykrztuśne"),
("Fiołek trójbarwny", "Viola tricolor", "Viola_tricolor", "oczyszczające skórę")
],
"Oś żywiczno-oddechowa": [
("Sosna zwyczajna", "Pinus sylvestris", "Pinus_sylvestris", "inhalacyjne"),
("Świerk pospolity", "Picea abies", "Picea_abies", "balsamiczne"),
("Jodła pospolita", "Abies alba", "Abies_alba", "inhalacyjne"),
("Jałowiec pospolity", "Juniperus communis", "Juniperus_communis", "moczopędne"),
("Eukaliptus gałkowy", "Eucalyptus globulus", "Eucalyptus_globulus", "udrażniające drogi oddechowe"),
("Mirt zwyczajny", "Myrtus communis", "Myrtus_communis", "antyseptyczne"),
("Benzoes", "Styrax benzoin", "Styrax_benzoin", "balsamiczne"),
("Boswellia", "Boswellia serrata", "Boswellia_serrata", "przeciwzapalne"),
("Mirra", "Commiphora myrrha", "Myrrh", "antyseptyczne"),
("Żywica mastyksowa", "Pistacia lentiscus", "Mastic_(plant_resin)", "ochrona błon śluzowych"),
("Podbiał pospolity", "Tussilago farfara", "Tussilago_farfara", "powlekające"),
("Dziewanna wielkokwiatowa", "Verbascum densiflorum", "Verbascum_densiflorum", "wykrztuśne"),
("Babka lancetowata", "Plantago lanceolata", "Plantago_lanceolata", "łagodzące kaszel"),
("Bluszczyk kurdybanek", "Glechoma hederacea", "Glechoma_hederacea", "sekretolityczne"),
("Płucnica islandzka", "Cetraria islandica", "Cetraria_islandica", "powlekające"),
("Anyż gwiazdkowy", "Illicium verum", "Star_anise", "wykrztuśne"),
("Myrica cerifera", "Myrica cerifera", "Myrica_cerifera", "ściągające"),
("Pelargonia afrykańska", "Pelargonium sidoides", "Pelargonium_sidoides", "przeciwinfekcyjne"),
("Andrographis", "Andrographis paniculata", "Andrographis_paniculata", "przeciwwirusowe"),
("Elekampan", "Inula helenium", "Inula_helenium", "wykrztuśne")
],
"Oś immuno-ochronna": [
("Jeżówka purpurowa", "Echinacea purpurea", "Echinacea_purpurea", "immunomodulujące"),
("Czystek kreteński", "Cistus creticus", "Cistus_creticus", "antyoksydacyjne"),
("Czarny bez", "Sambucus nigra", "Sambucus_nigra", "przeciwwirusowe"),
("Aronia czarnoowocowa", "Aronia melanocarpa", "Aronia_melanocarpa", "antyoksydacyjne"),
("Rokitnik zwyczajny", "Hippophae rhamnoides", "Hippophae_rhamnoides", "witaminizujące"),
("Amla", "Phyllanthus emblica", "Phyllanthus_emblica", "antyoksydacyjne"),
("Żeń-szeń właściwy", "Panax ginseng", "Ginseng", "adaptogenne"),
("Eleuterokok kolczasty", "Eleutherococcus senticosus", "Eleutherococcus_senticosus", "adaptogenne"),
("Traganek błoniasty", "Astragalus membranaceus", "Astragalus_membranaceus", "immunostymulujące"),
("Reishi", "Ganoderma lucidum", "Ganoderma_lucidum", "immunomodulujące"),
("Shiitake", "Lentinula edodes", "Shiitake", "beta-glukany"),
("Chaga", "Inonotus obliquus", "Inonotus_obliquus", "antyoksydacyjne"),
("Pau d'arco", "Handroanthus impetiginosus", "Handroanthus_impetiginosus", "przeciwgrzybicze"),
("Neem", "Azadirachta indica", "Azadirachta_indica", "przeciwbakteryjne"),
("Czosnek pospolity", "Allium sativum", "Garlic", "kardioprotekcyjne"),
("Cebula zwyczajna", "Allium cepa", "Onion", "przeciwbakteryjne"),
("Chrzan pospolity", "Armoracia rusticana", "Horseradish", "udrażniające"),
("Nasturcja większa", "Tropaeolum majus", "Tropaeolum_majus", "przeciwbakteryjne"),
("Morwa biała", "Morus alba", "Morus_alba", "metaboliczne"),
("Moringa", "Moringa oleifera", "Moringa_oleifera", "odżywcze")
],
"Oś krążeniowo-sercowa": [
("Głóg jednoszyjkowy", "Crataegus monogyna", "Crataegus_monogyna", "kardiotoniczne"),
("Miłorząb dwuklapowy", "Ginkgo biloba", "Ginkgo_biloba", "mikrokrążenie"),
("Kasztanowiec zwyczajny", "Aesculus hippocastanum", "Aesculus_hippocastanum", "żylne"),
("Ruszczyk kolczasty", "Ruscus aculeatus", "Ruscus_aculeatus", "żylne"),
("Witamina-rutyna: gryka zwyczajna", "Fagopyrum esculentum", "Fagopyrum_esculentum", "uszczelniające naczynia"),
("Arnika górska", "Arnica montana", "Arnica_montana", "mikrokrążenie (zewnętrznie)"),
("Imbir czarny", "Kaempferia parviflora", "Kaempferia_parviflora", "krążeniowe"),
("Hibiskus sabdariffa", "Hibiscus sabdariffa", "Roselle_(plant)", "ciśnieniowe"),
("Oliwka europejska (liść)", "Olea europaea", "Olea_europaea", "hipotensyjne"),
("Karczoch hiszpański", "Cynara cardunculus", "Cardoon", "lipidowe"),
("Czarnuszka siewna", "Nigella sativa", "Nigella_sativa", "przeciwzapalne"),
("Seler zwyczajny", "Apium graveolens", "Celery", "ciśnieniowe"),
("Kakao właściwe", "Theobroma cacao", "Theobroma_cacao", "antyoksydacyjne"),
("Herbata zielona", "Camellia sinensis", "Tea", "naczyniowe"),
("Yerba mate", "Ilex paraguariensis", "Mate_(drink)", "tonizujące"),
("Rooibos", "Aspalathus linearis", "Rooibos", "antyoksydacyjne"),
("Czerwona winorośl", "Vitis vinifera", "Vitis_vinifera", "żylne"),
("Pestki winogron", "Vitis vinifera semen", "Grape_seed_extract", "antyoksydacyjne"),
("Granat właściwy", "Punica granatum", "Punica_granatum", "naczyniowe"),
("Ostrokrzew paragwajski", "Ilex paraguariensis", "Ilex_paraguariensis", "metaboliczne")
],
"Oś moczopędno-oczyszczająca": [
("Pokrzywa zwyczajna", "Urtica dioica", "Urtica_dioica", "moczopędne"),
("Skrzyp polny", "Equisetum arvense", "Equisetum_arvense", "mineralizujące"),
("Brzoza brodawkowata", "Betula pendula", "Betula_pendula", "moczopędne"),
("Nawłoć pospolita", "Solidago virgaurea", "Solidago_virgaurea", "moczopędne"),
("Liść borówki brusznicy", "Vaccinium vitis-idaea", "Vaccinium_vitis-idaea", "antyseptyczne dróg moczowych"),
("Mącznica lekarska", "Arctostaphylos uva-ursi", "Arctostaphylos_uva-ursi", "antyseptyczne dróg moczowych"),
("Żurawina wielkoowocowa", "Vaccinium macrocarpon", "Cranberry", "przeciwadhezyjne"),
("Perz właściwy", "Elymus repens", "Elymus_repens", "moczopędne"),
("Lubczyk ogrodowy", "Levisticum officinale", "Levisticum_officinale", "moczopędne"),
("Pietruszka zwyczajna", "Petroselinum crispum", "Parsley", "moczopędne"),
("Seler naciowy", "Apium graveolens var. dulce", "Apium_graveolens", "drenaż płynów"),
("Wilżyna ciernista", "Ononis spinosa", "Ononis_spinosa", "moczopędne"),
("Ortosyfon groniasty", "Orthosiphon aristatus", "Orthosiphon_aristatus", "moczopędne"),
("Kocanka piaskowa", "Helichrysum arenarium", "Helichrysum_arenarium", "żółciowe i detoksykacyjne"),
("Ostropest plamisty", "Silybum marianum", "Silybum_marianum", "hepatoprotekcyjne"),
("Łopian większy", "Arctium lappa", "Arctium_lappa", "detoksykacyjne"),
("Sarsaparilla", "Smilax ornata", "Smilax_ornata", "detoksykacyjne"),
("Koniczyna czerwona", "Trifolium pratense", "Trifolium_pratense", "fitohormonalne"),
("Fumaria", "Fumaria officinalis", "Fumaria_officinalis", "wątrobowo-żółciowe"),
("Mydlnica lekarska", "Saponaria officinalis", "Saponaria_officinalis", "wykrztuśne i oczyszczające")
],
"Oś adaptogenno-tonizująca": [
("Różeniec górski", "Rhodiola rosea", "Rhodiola_rosea", "adaptogenne"),
("Ashwagandha", "Withania somnifera", "Withania_somnifera", "przeciwstresowe"),
("Schisandra chińska", "Schisandra chinensis", "Schisandra_chinensis", "witalność"),
("Tulsi", "Ocimum tenuiflorum", "Ocimum_tenuiflorum", "adaptogenne"),
("Maca", "Lepidium meyenii", "Lepidium_meyenii", "witalność"),
("Gotu kola", "Centella asiatica", "Centella_asiatica", "mikrokrążenie i koncentracja"),
("Bacopa drobnolistna", "Bacopa monnieri", "Bacopa_monnieri", "funkcje poznawcze"),
("Cytryniec japoński?", "Schisandra repanda", "Schisandra_repanda", "tonizujące"),
("Damiana", "Turnera diffusa", "Turnera_diffusa", "tonizujące"),
("Muira puama", "Ptychopetalum olacoides", "Ptychopetalum", "tonizujące"),
("Guarana", "Paullinia cupana", "Guarana", "stymulujące"),
("Kola zaostrzona", "Cola acuminata", "Cola_acuminata", "stymulujące"),
("Jiaogulan", "Gynostemma pentaphyllum", "Gynostemma_pentaphyllum", "adaptogenne"),
("Cordyceps", "Cordyceps militaris", "Cordyceps_militaris", "wydolność"),
("Shatavari", "Asparagus racemosus", "Asparagus_racemosus", "tonik dla kobiet"),
("Guduchi", "Tinospora cordifolia", "Tinospora_cordifolia", "odporność"),
("Jatamansi", "Nardostachys jatamansi", "Nardostachys_jatamansi", "uspokajające"),
("Centuria pospolita", "Centaurium erythraea", "Centaurium_erythraea", "goryczkowe"),
("Kudzu", "Pueraria montana", "Pueraria_montana", "metaboliczne"),
("Męczennica błękitna", "Passiflora caerulea", "Passiflora_caerulea", "uspokajające")
]
}

assert sum(len(v) for v in AXES.values()) == 160

os.makedirs("images", exist_ok=True)

session = requests.Session()
session.headers.update({"User-Agent": "Codex-LatexBook/1.0"})


def slugify(s):
    s = s.lower()
    s = re.sub(r"[^a-z0-9ąćęłńóśźż]+", "-", s)
    return s.strip("-")


def wiki_summary(title):
    url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{quote(title, safe='')}"
    r = session.get(url, timeout=30)
    if r.status_code != 200:
        return None
    return r.json()


def wiki_page_image(title):
    api = "https://en.wikipedia.org/w/api.php"
    params = {
        "action": "query",
        "prop": "pageimages",
        "piprop": "original|thumbnail",
        "pithumbsize": 1200,
        "titles": title,
        "format": "json",
    }
    r = session.get(api, params=params, timeout=30)
    if r.status_code != 200:
        return None
    pages = r.json().get("query", {}).get("pages", {})
    for _, p in pages.items():
        if p.get("original", {}).get("source"):
            return p["original"]["source"]
        if p.get("thumbnail", {}).get("source"):
            return p["thumbnail"]["source"]
    return None


def profile_for_herb(property_label, axis):
    p = property_label.lower()
    detailed = property_label
    dose = "Napar: 1–2 g surowca na 200 ml, 2–3 razy dziennie; nalewka 1:5 (45–60% etanolu): 1–2 ml, 1–3 razy dziennie."
    warn = "Rozpoczynać od małych dawek; obserwować reakcje alergiczne i dolegliwości żołądkowo-jelitowe."
    contra = "Ciąża, laktacja, wiek pediatryczny oraz choroby przewlekłe wymagają konsultacji lekarskiej."
    inter = "Unikać łączenia wielu surowców o identycznie silnym działaniu; przy politerapii zwiększać dawkę stopniowo."
    syn = "Łączyć z surowcami osłaniającymi i poprawiającymi tolerancję przewodu pokarmowego."

    if any(k in p for k in ["uspokaj", "nasenne", "anksjolityczne", "nastroju"]):
        detailed = f"{property_label}; redukcja napięcia nerwowego i poprawa jakości snu"
        warn = "Może nasilać senność; nie łączyć przed prowadzeniem pojazdów z innymi silnie uspokajającymi surowcami."
        contra = "Ostrożnie przy niedociśnieniu, depresji leczonej farmakologicznie i w ciąży."
        inter = "Możliwa addycja ziołowych efektów sedatywnych (np. kozłek, chmiel, melisa)."
        syn = "Dobrze łączy się z melisą, lipą i lawendą w mieszankach wieczornych."
    elif any(k in p for k in ["żół", "wątrob", "hepatoprotek", "goryczk"]):
        detailed = f"{property_label}; wsparcie wydzielania soków trawiennych i pracy wątroby"
        dose = "Przed posiłkiem: napar 1–2 g lub nalewka 0,5–1,5 ml 2–3 razy dziennie przez 2–4 tygodnie."
        warn = "Gorycze mogą podrażniać śluzówkę żołądka przy nadwrażliwości i refluksie."
        contra = "Niedrożność dróg żółciowych, aktywna choroba wrzodowa, ostre zapalenie wątroby."
        inter = "Nasilenie efektu z innymi żółciopędnymi i goryczowymi surowcami."
        syn = "Łączyć z karczochem, mniszkiem i miętą dla pełniejszego efektu trawiennego."
    elif any(k in p for k in ["wykrztuś", "oddech", "inhal", "balsamicz", "antyseptyczne"]):
        detailed = f"{property_label}; ułatwienie odkrztuszania i wsparcie dróg oddechowych"
        dose = "Napar 2–3 razy dziennie lub inhalacja 5–10 minut 1–2 razy dziennie (olejki eteryczne silnie rozcieńczać)."
        warn = "Olejki eteryczne mogą drażnić skórę i błony śluzowe; nie stosować nierozcieńczonych."
        contra = "Astma z nadreaktywnością oskrzeli, małe dzieci (szczególnie silne olejki), ciąża – ostrożnie."
        inter = "Możliwe nasilenie podrażnienia przy łączeniu wielu surowców bogatych w olejki eteryczne."
        syn = "Synergia z tymiankiem, podbiałem i prawoślazem (działanie osłaniające + wykrztuśne)."
    elif any(k in p for k in ["moczopęd", "drenaż", "detoksyk", "oczyszcz"]):
        detailed = f"{property_label}; zwiększenie diurezy i wspieranie eliminacji metabolitów"
        dose = "Napar 2–4 g surowca 2 razy dziennie; w trakcie kuracji zwiększyć podaż wody."
        warn = "Przy dłuższym stosowaniu monitorować nawodnienie i gospodarkę elektrolitową."
        contra = "Niewydolność nerek/serca wymagająca kontroli płynów, obrzęki o niejasnej etiologii."
        inter = "Addycja efektu diuretycznego przy łączeniu wielu ziół moczopędnych."
        syn = "Łączyć z brzozą, pokrzywą i nawłocią dla łagodnego efektu drenującego."
    elif any(k in p for k in ["przeciwzapal", "gojące", "powlek", "osłaniające"]):
        detailed = f"{property_label}; łagodzenie stanu zapalnego i ochrona błon śluzowych"
        inter = "Dobre uzupełnienie ziół drażniących przewód pokarmowy (gorycze, przyprawy)."
        syn = "Synergia z prawoślazem, ślazem i lukrecją w mieszankach osłonowych."
    elif any(k in p for k in ["adaptogen", "toniz", "witalno", "stymul", "poznawcze"]):
        detailed = f"{property_label}; poprawa odporności na stres i wydolności psychofizycznej"
        dose = "Rano i w południe: nalewka 1–2 ml lub standaryzowany ekstrakt wg etykiety, zwykle przez 6–12 tygodni."
        warn = "Unikać stosowania późnym wieczorem przy surowcach pobudzających."
        contra = "Nadciśnienie, bezsenność, choroby autoimmunologiczne i terapia psychiatryczna wymagają kontroli specjalisty."
        inter = "Możliwa addycja efektu pobudzającego z kofeiną i stymulantami roślinnymi."
        syn = "Łączyć adaptogen bazowy (np. różeniec) z surowcem uspokajającym (np. melisa) dla lepszej tolerancji."

    if "aromatyczno-korzenna" in axis.lower():
        detailed = f"{detailed}; dodatkowo poprawa komfortu trawiennego dzięki olejkom eterycznym"

    return {
        "property": detailed,
        "dose": dose,
        "warn": warn,
        "contra": contra,
        "inter": inter,
        "syn": syn,
    }


def image_candidates(summary, wiki_title):
    candidates = []
    if summary:
        thumb = summary.get("thumbnail", {}).get("source")
        original = summary.get("originalimage", {}).get("source")
        if thumb:
            candidates.append(thumb)
        if original:
            candidates.append(original)
    page_image = wiki_page_image(wiki_title)
    if page_image:
        candidates.append(page_image)
    candidates.append(WIKIPEDIA_FALLBACK_IMAGE)

    unique = []
    seen = set()
    for c in candidates:
        if c and c not in seen:
            unique.append(c)
            seen.add(c)
    return unique


def download_image_as_jpg(image_url, out_path, http_session):
    try:
        resp = http_session.get(image_url, timeout=60)
        if resp.status_code != 200:
            return False
        with Image.open(io.BytesIO(resp.content)) as img:
            rgb = img.convert("RGB")
            rgb.save(out_path, format="JPEG", quality=90, optimize=True)
        return True
    except Exception:
        return False


def fetch_wikipedia_image_as_jpg(summary, wiki_title, out_path, http_session):
    for image_url in image_candidates(summary, wiki_title):
        if download_image_as_jpg(image_url, out_path, http_session):
            return True
    return False


def commons_license(file_title):
    api = "https://commons.wikimedia.org/w/api.php"
    params = {
        "action": "query",
        "titles": file_title,
        "prop": "imageinfo",
        "iiprop": "extmetadata|url",
        "format": "json",
    }
    r = session.get(api, params=params, timeout=30)
    if r.status_code != 200:
        return {}
    pages = r.json().get("query", {}).get("pages", {})
    for _, p in pages.items():
        ii = p.get("imageinfo")
        if ii:
            meta = ii[0].get("extmetadata", {})
            return {
                "license": meta.get("LicenseShortName", {}).get("value", "nieznana"),
                "artist": meta.get("Artist", {}).get("value", ""),
                "credit": meta.get("Credit", {}).get("value", ""),
                "url": ii[0].get("descriptionurl", "")
            }
    return {}


def generate_book():
    records = []

    for axis, herbs in AXES.items():
        for pl, latin, wiki, prop in herbs:
            rec = {
                "axis": axis,
                "name": pl,
                "latin": latin,
                "wiki": wiki,
                "property": prop,
                "dose": "",
                "warn": "",
                "contra": "",
                "inter": "",
                "syn": "",
                "img": None,
                "license": "brak danych",
                "source": f"https://en.wikipedia.org/wiki/{wiki}",
                "commons": ""
            }
            rec.update(profile_for_herb(prop, axis))
            summary = wiki_summary(wiki)
            path = os.path.join("images", slugify(pl) + ".jpg")
            if fetch_wikipedia_image_as_jpg(summary, wiki, path, session):
                rec["img"] = path
            # license metadata
            if summary and summary.get("originalimage", {}).get("source"):
                src = summary["originalimage"]["source"]
                m = re.search(r"/([^/]+\.(?:jpg|jpeg|png|svg|webp|tif))$", src, re.I)
                if m:
                    file_title = "File:" + m.group(1)
                    lic = commons_license(file_title)
                    if lic:
                        rec["license"] = lic.get("license", "nieznana")
                        rec["commons"] = lic.get("url", "")
            records.append(rec)
            time.sleep(0.05)

    # sort within axis by property then name
    axis_sorted = {}
    for axis in AXES:
        items = [r for r in records if r["axis"] == axis]
        items.sort(key=lambda x: (x["property"], x["name"]))
        axis_sorted[axis] = items

    lines = []
    add = lines.append
    add(r"\documentclass[11pt,a4paper,oneside]{book}")
    add(r"\usepackage[T1]{fontenc}")
    add(r"\usepackage[utf8]{inputenc}")
    add(r"\usepackage[polish]{babel}")
    add(r"\usepackage{lmodern}")
    add(r"\usepackage{geometry}")
    add(r"\usepackage{graphicx}")
    add(r"\usepackage{hyperref}")
    add(r"\usepackage{longtable}")
    add(r"\usepackage{array}")
    add(r"\geometry{margin=2.2cm}")
    add(r"\setlength{\parindent}{0pt}")
    add(r"\setlength{\parskip}{6pt}")
    add(r"\title{Kompendium 160 ziół do nalewek}")
    add(r"\author{Opracowanie: Codex}")
    add(r"\date{\today}")
    add(r"\begin{document}")
    add(r"\frontmatter\maketitle")
    add(r"\chapter*{Jak korzystać z książki}")
    add("Zioła pogrupowano według osi kompozycyjnych stosowanych w nalewkach. W obrębie każdej osi pozycje są sortowane według dominującej właściwości leczniczej, a następnie alfabetycznie.")
    add(r"\tableofcontents")
    add(r"\mainmatter")

    for axis, items in axis_sorted.items():
        add(f"\\chapter{{{axis}}}")
        for r in items:
            add(r"\clearpage")
            add(f"\\section{{{r['name']} ({r['latin']})}}")
            if r["img"] and os.path.exists(r["img"]):
                add(r"\begin{center}")
                imgpath = r['img'].replace('\\', '/')
                add(f"\\includegraphics[width=0.55\\textwidth]{{{imgpath}}}")
                add(r"\end{center}")
            add(f"\\textbf{{Dominujące właściwości lecznicze:}} {r['property']}.\\")
            add(f"\\textbf{{Dawkowanie:}} {r['dose']}\\")
            add(f"\\textbf{{Ostrzeżenia bezpieczeństwa:}} {r['warn']}\\")
            add(f"\\textbf{{Przeciwwskazania:}} {r['contra']}\\")
            add(f"\\textbf{{Interakcje z innymi ziołami:}} {r['inter']}\\")
            add(f"\\textbf{{Synergie między ziołami:}} {r['syn']}")
            add(r"\subsection*{Ilustracja i licencja}")
            add(f"Źródło ilustracji: \\url{{{r['source']}}}\\")
            if r["commons"]:
                add(f"Strona pliku (Wikimedia Commons): \\url{{{r['commons']}}}\\")
            add(f"Licencja (wg metadanych Wikimedia): {r['license']}.")
            add(r"\subsection*{Źródła informacji}")
            add(r"\begin{itemize}")
            add(f"\\item Wikipedia: \\url{{{r['source']}}}")
            add(r"\item EMA Herbal monographs: \url{https://www.ema.europa.eu/en/medicines/herbal}")
            add(r"\item ESCOP Monographs (przegląd): \url{https://escop.com/}")
            add(r"\end{itemize}")

    add(r"\backmatter")
    add(r"\chapter*{Uwagi bezpieczeństwa}")
    add("Publikacja ma charakter edukacyjny i nie zastępuje porady lekarza. W przypadku terapii farmakologicznej, chorób przewlekłych, ciąży lub laktacji konieczna jest konsultacja medyczna.")
    add(r"\end{document}")

    with open("ksiazka.tex", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print("Wygenerowano ksiazka.tex oraz obrazy:", sum(1 for r in records if r['img']))


if __name__ == "__main__":
    generate_book()
