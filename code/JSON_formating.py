
import json
import re
import hashlib
import base64
import unicodedata

from pathlib import Path
from collections import Counter


# ============================================================
# 1. SETTINGS
# ============================================================

INPUT_DIR = Path("data")
OUTPUT_DIR = Path("metadata")

OUTPUT_DIR.mkdir(exist_ok=True)

SPEAKERS_FILE = OUTPUT_DIR / "speakers.json"
SPEECHES_FILE = OUTPUT_DIR / "speeches.json"
REVIEW_FILE = OUTPUT_DIR / "speaker_review.txt"


COUNTRY = "Greece"
LANGUAGE = "Greek"
SOURCE = "Greek Parliament Plenary Sessions (1989-2019) (2019). Version 1.0.0. CLARIN:EL"
BODY = "Unicameral"


# Add corrections here when you discover OCR spelling variants.
# The key is the incorrect spelling; the value is the preferred name.
NAME_ALIASES = {
    # "Incorrect OCR spelling": "Correct canonical name",
    'Anτωνης Δροσογιαννης' : 'Αντωνιος Δροσογιαννης',
    'Aθανάσιος Τσαλδάρης' : 'Αθανάσιος Τσαλδάρης',
    'Aποστολος Κακλαμανης': 'Αποστολος Κακλαμανης',
    'Bασιλης Κεδικογλου' : 'Βασιλειος Κεδικογλου',
    'Eyaγγελος Γιαννοπουλος' : 'Ευαγγελος Γιαννοπουλος',
    'Iωαννης Βαρβιτσιωτης' : 'Ιωαννης Βαρβιτσιωτης',
    'Iωαννης Παλαιοκρασσας' : 'Ιωαννης Παλαιοκρασσας',
    'Kωνσταντινος Μητσοτακης': 'Κωνσταντινος Μητσοτακης',
    'Xρηστος Ροκοφυλλος': 'Χρηστος Ροκοφυλλος',
    'Αθανασιος Παπαχρηστου': 'Αθανασιος Παπαχρηστος',
    'Αμαλια-Μελινα Μερκουρη':'Αμαλια-Μαρια Μερκουρη',
    'Αναστασιος Κρικελλης': 'Αναστασιος Κρικελης',
    'Αναστασιος Σπηλιωπουλος' : 'Αναστασιος Σπηλιοπουλος',
    'Ανδρεας Γ. Παπανδρεου': 'Ανδρεας Παπανδρεου',
    'Αννα Ψαρουδα Μπενακη': 'Αννα Μπενακη-Ψαρουδα',
    'Αντωνhς Δροσογιαννης' : 'Αντωνιος Δροσογιαννης',
    'Αντωνhς Σαμαρας' : 'Αντωνιος Σαμαρας',
    'Αντωνης Δροσογιαννης': 'Αντωνιος Δροσογιαννης',
    'Αντωνης Σαμαρας' : 'Αντωνιος Σαμαρας',
    'Αντωνης Σκυλλακος' : 'Αντωνιος Σκυλλακος',
    'Αντωνιος Φουσσας' : 'Αντωνιος Φουσας',
    'Αποστολος Τσοχατζοπουλος': 'Αποστολος-Αθανασιος Τσοχατζοπουλος',
    'Βασιλειος Κεδικοδγλου': 'Βασιλειος Κεδικογλου',
    'Βασιλης Κεδικογλου' : 'Βασιλειος Κεδικογλου',
    'Γεωργιος Θ. Λιανης' : 'Γεωργιος Λιανης',
    'Γεώργιος Μοραΐτης' : 'Γεωργιος Μωραϊτης',
    'Γεωργιος Μωραΐτης' : 'Γεωργιος Μωραϊτης',
    'Γεωργος Λιανης' : 'Γεωργιος Λιανης',
    'Γιαννης Αλευρας' : 'Ιωαννης Αλευρας',
    'Γιαννης Ν. Αλευρας' : 'Ιωαννης Αλευρας',
    'Γιαννης Ποττακης': 'Ιωαννης Ποττακης',
    'Γιαννης Σκουλαρικης' : 'Ιωαννης Σκουλαρικης',
    'Γιαννης Χαραλαμποπουλος' : 'Ιωαννης Χαραλαμποπουλος',
    'Γιαννης Χαραλαμπους' : 'Ιωαννης Χαραλαμπους',
    'Γιωργος Αδαμοπουλος' : 'Γιωργος Αδαμοπουλος',
    'Γιωργος Γεννηματας' : 'Γεωργιος Γεννηματας',
    'Γιωργος Κατσιμπαρδης' : 'Γεωργιος Κατσιμπαρδης',
    'Γιωργος Μωραϊτης' : 'Γεωργιος Μωραϊτης',
    'Γιωργος Μωραΐτης' : 'Γεωργιος Μωραϊτης',
    'Γιωργος Παναγιωτοπουλος' : 'Γεωργιος Παναγιωτοπουλος',
    'Γιωργος Παπανδρεου' : 'Γεωργιος Παπανδρεου',
    'Γιωργος Πετσος' : 'Γεωργιος Πετσος',
    'Γιωργος Σουφλιας' : 'Γεωργιος Σουφλιας',
    'Γρηγορης Γιαννακος' : 'Γρηγοριος Γιανναρος',
    'Γρηγορης Νιωτης' : 'Γρηγοριος Νιωτης',
    'Γρηγορης Σολωμος' : 'Γρηγοριος Σολωμος',
    'Δημητρhς Μπεης' : 'Δημητριος Μπεης',
    'Δημητρης Ανδρουλακης' : 'Δημητριος Ανδρουλακης',
    'Δημητρης Βουνατσος' : 'Δημητριος Βουνατσος',
    'Δημητρης Γεωργακοπουλος' : 'Δημητριος Γεωργακοπουλος',
    'Δημητρης Μανικας' : 'Δημητριος Μανικας',
    'Δημητρης Μπεης' : 'Δημητριος Μπεης',
    'Δημητρης Ρεπας' : 'Δημητριος Ρεππας',
    'Δημητρης Ρεππας' : 'Δημητριος Ρεππας',
    'Δημητρης Τσοβολας' : 'Δημητριος Τσοβολας',
    'Δημητριος Ιωαννης Σταματης' : 'Δημητριος Ι. Σταματης',
    'Δημητριος Ιωαννου Σταματης' : 'Δημητριος Ι. Σταματης',
    'Δημητριος Ρεπας' : 'Δημητριος Ρεππας',
    'Εμμανουηλ Παπαστεφανακhς' : 'Εμμανουηλ Παπαστεφανακης',
    'Επαμεινωντας Ζαφειροπουλος':'Επαμεινωνδας Ζαφειροπουλος',
    'Θ. Αναγνωστόπουλος' : 'Θεόδωρος Αναγνωστόπουλος',
    'Θεόδ. Αναγνωστόπουλο' : 'Θεόδωρος Αναγνωστόπουλος',
    'Ι. Παλαιοκρασσας' : 'Ιωαννης Παλαιοκρασσας',
    'Ιαωννης Γλαβινας' : 'Ιωαννης Γλαβινας',
    'Ισαακ Λαυρεντιδης' : 'Ισαακ Λαρευντιδης',
    'Κ. Γειτονας': 'Κωνσταντινος Γειτονας',
    'Κιμωνας Κουλουρης' : 'Κιμων Κουλουρης',
    'Κωνσταντινο Μητσοτακης' : 'Κωνσταντινος Μητσοτακης',
    'Κωνσταντινος Λιασκaς' : 'Κωνσταντινος Λιασκας',
    'Κωστας Γειτονας' : 'Κωνσταντινος Γειτονας',
    'Λευτερης Παπαγεωργοπουλος' : 'Ελευθεριος Παπαγεωργοπουλος',
    'Μακης Κουρης' : 'Γερασιμος Κουρης',
    'Μανoλης Δρεττακης' : 'Μανολης Δρεττακης',
    'Μανωλης Δρετακης' : 'Μανολης Δρεττακης',
    'Μανωλης Δρεττακης' : 'Μανολης Δρεττακης',
    'Μανωλης Παπαστεφανακης' : 'Μανολης Παπαστεφανακης',
    'Μαρινα Διζη' : 'Μαρινα Διζη-Πατσουρεα',
    'Μιχαηλ Γαλελιανος': 'Μιχαηλ Γαλενιανος',
    'Μιχαηλ Παπακωνσταντινου' : 'Μιχαλης Παπακωνσταντινου',
    'Ν. Κατσαρός' : 'Νικόλαος Κατσαρός',
    'Νικολαος Καλες' : 'Νικολαος Καλλες',
    'Νικολαος Κωνσταντοποπουλος' : 'Νικολαος Κωνσταντοπουλος',
    'Νικόλας Κατσαρός' : 'Νικόλαος Κατσαρός',
    'Νικόλας Κατσαρός' : 'Νικόλαος Κατσαρός',
    'Νικος Κωνσταντοπουλος' : 'Νικολαος Κωνσταντοπουλος',
    'Παναγιώτης N.Κρητικός' : 'Παναγιώτης Κρητικός',
    'Παναγιωτης Ν. Κρητικος' : 'Παναγιώτης Κρητικός',
    'Σπυριδων Καλουσης': 'Σπυριδων Καλουδης',
    'Σπυρος Καλουσης' : 'Σπυριδων Καλουδης',
    'Τζανnης Τζανnετακης' : 'Τζαννης Τζαννετακης',
    'Φωτης Κουβελης': 'Φωτιος Κουβελης'

}


# Greek month names
MONTHS = {
    "ιανουαριου": "01",
    "φεβρουαριου": "02",
    "μαρτιου": "03",
    "απριλιου": "04",
    "μαιου": "05",
    "ιουνιου": "06",
    "ιουλιου": "07",
    "αυγουστου": "08",
    "σεπτεμβριου": "09",
    "οκτωβριου": "10",
    "νοεμβριου": "11",
    "δεκεμβριου": "12",
}


# Speaker labels that identify a role rather than a person's name
ROLE_LABELS = {
    "ΠΡΟΕΔΡΟΣ",
    "ΠΡΟΕΔΡΕΥΩΝ",
    "ΑΝΤΙΠΡΟΕΔΡΟΣ",
    "ΑΝΤΙΠΡΟΕΔΡΕΥΩΝ",
}

#these do not get separate speaker_ids, text is appended to previous speaker
COLLECTIVE_LABELS = {
    "ΠΟΛΛΟΙ ΒΟΥΛΕΥΤΕΣ",
    "ΒΟΥΛΕΥΤΕΣ",
    "ΕΝΑΣ ΒΟΥΛΕΥΤΗΣ",
    "ΠΟΛΛΟΙ ΣΥΝΑΔΕΛΦΟΙ", 
    "Ψψtelexωω",
    "Τηλεγρ. Διευθυνση",
    "Τελωνειο Βεροιας Προς",
    "Ταχ. Δ/Νση",
    "Τ.Κ.",
    "Νομιμοτητα Διαδικασιων",
    "Κλαδος Αστυνομιας - Ασφαλειας Προς",
    "Και Ο Προανακριτικος Λειτουργος Της Βουλης",
    "Ελληνικη Εταιρεια Πετρελαιων Phones",
    "Δ/Νση",
    "Γ' Τα Προσοντα Του Ανακριτη",
    "Αριθμ. Πρωτ.",
    "Αριθ. Πρωτ.",
    "Αθλητισμος -Ολυμπιακοι Αγωνες",
    "Α.Π.",
    "3. Α.Κ. Α/Τμημα",
    "101 65 Αθηνα Κοιν.",
    "(Επικυρωση Πρακτικων", 
    "Αγροτικος Τομεας"
}


# ============================================================
# 2. TEXT NORMALISATION
# ============================================================

def normalize_text(text):

    text = unicodedata.normalize("NFD", text)

    text = "".join(
        char for char in text
        if unicodedata.category(char) != "Mn"
    )

    text = text.upper()

    return re.sub(r"\s+", " ", text).strip()


def normalize_name(name):

    name = normalize_text(name)

    # Remove punctuation but preserve Greek letters
    name = re.sub(r"[^Α-ΩA-Z0-9 ]", " ", name)

    # Treat final sigma and ordinary sigma as equivalent, maybe rendudant due to text.upper()
    name = name.replace("ς", "σ")

    return re.sub(r"\s+", " ", name).strip()


def clean_display_name(name):

    name = re.sub(r"\s+", " ", name).strip()

    # Convert OCR uppercase names to title case
    if name.isupper():
        name = name.title()

    return name


def canonical_name(name):

    key = normalize_name(name)

    aliases = {
        normalize_name(old): new
        for old, new in NAME_ALIASES.items()
    }

    return aliases.get(key, clean_display_name(name))


# ============================================================
# 3. DATE AND PARLIAMENTARY METADATA
# ============================================================

def extract_date(line):

    # Only examine actual date headings, not dates in quoted letters
    is_heading = (
        re.match(
            r"^\s*(Δευτέρα|Τρίτη|Τετάρτη|Πέμπτη|Παρασκευή|Σάββατο|Κυριακή)",
            line,
            re.IGNORECASE
        )
        or re.match(
            r"^\s*Αθήνα.*σήμερα",
            line,
            re.IGNORECASE
        )
    )

    if not is_heading:
        return None

    match = re.search(
        r"(\d{1,2})\s+([Α-ΩΆΈΉΊΌΎΏΪΫα-ωάέήίόύώϊϋΐΰ]+)\s+(\d{4})",
        line,
        re.IGNORECASE
    )

    if not match:
        return None

    day, month, year = match.groups()

    month_key = normalize_text(month).lower()

    month_number = MONTHS.get(month_key)

    if month_number is None:
        return None

    return f"{year}-{month_number}-{int(day):02d}"



def extract_metadata(line, metadata):

    compact = re.sub(r"\s+", "", normalize_text(line))

    # Parliamentary period
    match = re.search(
        r"([Α-Ω]+)['΄`’]*ΠΕΡΙΟΔΟΣ",
        compact
    )

    if match:
        metadata["period"] = match.group(1)

    # Parliamentary session
    match = re.search(
        r"ΣΥΝΟΔΟΣ([Α-Ω])(?:$|[^Α-Ω])",
        compact
    )

    if match:
        metadata["session"] = match.group(1)

    # Meeting number
    match = re.search(
        r"ΣΥΝΕΔΡΙΑΣΗ([Α-Ω])(?:$|[^Α-Ω])",
        compact
    )

    if match:
        metadata["meeting"] = match.group(1)

    # Date
    date = extract_date(line)

    if date:
        metadata["date"] = date


# ============================================================
# 4. IDENTIFY SPEAKER LINES
# ============================================================

def looks_like_name(name, from_parentheses=False):

    name = name.strip()

    words = re.findall(
        r"[Α-ΩΆΈΉΊΌΎΏΪΫα-ωάέήίόύώϊϋΐΰ]+",
        name
    )

    if len(words) < 2:
        return False

    key = normalize_name(name)

    if key in COLLECTIVE_LABELS:
        return False

    if any(label in key for label in COLLECTIVE_LABELS):
        return False

    # Names inside a recognised role's parentheses can be title case
    if from_parentheses:
        return True

    # Ordinary speaker labels are generally uppercase in this corpus
    return name.upper() == name


def parse_speaker_label(label):

    label = label.strip()

    # Handle labels such as:
    # ΠΡΟΕΔΡΟΣ (Αθανάσιος Τσαλδάρης)
    match = re.match(
        r"^(.*?)\s*\((.*?)\)\s*$",
        label
    )

    if match:

        prefix = match.group(1).strip()
        inside = match.group(2).strip()

        prefix_key = normalize_name(prefix)

        if prefix_key in ROLE_LABELS:

            speaker_name = inside
            role = prefix

            from_parentheses = True

            role_description = ""

        else:

            # Example:
            # ΜΙΛΤΙΑΔΗΣ ΕΒΕΡΤ (Υπ. Υγείας...)
            speaker_name = prefix
            role = ""

            from_parentheses = False

            role_description = inside

    else:

        speaker_name = label
        role = ""

        from_parentheses = False
        role_description = ""

    if not looks_like_name(
        speaker_name,
        from_parentheses
    ):
        return None

    return {
        "name": canonical_name(speaker_name),
        "role": role,
        "role_description": role_description
    }


def identify_speaker_line(line):

    # Some OCR lines omit the colon after the speaker label.
    # Handle the most common President/Presiding Officer cases.

    no_colon = re.match(
        r"^\s*((?:ΠΡΟΕΔΡΟΣ|ΠΡΟΕΔΡΕΥΩΝ)\s*\([^)]{3,100}\))\s*(.+)$",
        line,
        re.IGNORECASE
    )

    if no_colon:

        label = no_colon.group(1)
        remaining_text = no_colon.group(2).strip()

        if remaining_text.startswith(":"):
            remaining_text = remaining_text[1:].strip()

        parsed = parse_speaker_label(label)

        if parsed:
            return parsed, remaining_text

    # Standard format:
    # NAME: speech text
    match = re.match(
        r"^\s*([^:]{2,120}):\s*(.*)$",
        line
    )

    if not match:
        return None

    label = match.group(1).strip()
    speech_start = match.group(2).strip()

    parsed = parse_speaker_label(label)

    if parsed:
        return parsed, speech_start

    return None


# ============================================================
# 5. SPEAKER DATABASE AND UNIQUE IDs
# ============================================================

def load_speakers():

    if SPEAKERS_FILE.exists():

        with SPEAKERS_FILE.open(
            "r",
            encoding="utf-8"
        ) as f:

            speakers = json.load(f)

    else:

        speakers = []

    return speakers


def create_speaker_database(speakers):

    database = {}

    for speaker in speakers:

        key = normalize_name(speaker["Name"])

        database[key] = speaker

    return database


def next_speaker_id(speakers):

    existing_ids = [
        int(s["Speaker_ID"])
        for s in speakers
        if str(s["Speaker_ID"]).isdigit()
    ]

    if existing_ids:
        return max(existing_ids) + 1

    return 1


def get_or_create_speaker(
    name,
    speakers,
    database,
    next_id
):

    name = canonical_name(name)
    key = normalize_name(name)

    if key in database:

        return database[key]["Speaker_ID"], next_id

    speaker_id = str(next_id).zfill(10)

    new_speaker = {
        "Speaker_ID": speaker_id,
        "Name": name,
        "Gender": None,
        "Birth": None,
        "Party": None,
        "Terms": [],
        "Ideology": None,
        "Country": COUNTRY,
        "Source": SOURCE
    }

    speakers.append(new_speaker)

    database[key] = new_speaker

    next_id += 1

    return speaker_id, next_id


# ============================================================
# 6. UNIQUE SPEECH IDS
# ============================================================

def create_speech_id(source_file, line_number, speaker_id):

    unique_string = (
        f"{source_file}|{line_number}|{speaker_id}"
    )

    digest = hashlib.sha256(
        unique_string.encode("utf-8")
    ).digest()

    short_id = base64.urlsafe_b64encode(
        digest
    ).decode("ascii").rstrip("=")[:20]

    source_id = f"i-{short_id}"

    return f"Greece_{source_id}", source_id


# ============================================================
# 7. PROCESS ONE TXT FILE
# ============================================================

def process_file(
    file,
    speakers,
    database,
    next_id,
    speaker_counts
):

    text = file.read_text(encoding="utf-8")

    lines = text.splitlines()

    speeches = []

    current_speech = None
    speech_text = []

    metadata = {
        "date": None,
        "period": None,
        "session": None,
        "meeting": None
    }

    source_file = file.name

    def save_current_speech():

        nonlocal current_speech, speech_text

        if current_speech is None:
            return

        content = "\n".join(speech_text).strip()

        if not content:
            current_speech = None
            speech_text = []
            return

        current_speech["Text"] = content

        speeches.append(current_speech)

        current_speech = None
        speech_text = []

    for line_number, line in enumerate(lines, start=1):

        # Internal file markers in merged yearly TXT files
        marker = re.match(
            r"^\s*---\s*(.*?)\s*---\s*$",
            line
        )

        if marker:

            save_current_speech()

            source_file = marker.group(1)

            metadata = {
                "date": None,
                "period": None,
                "session": None,
                "meeting": None
            }

            continue

        # Update sitting metadata
        extract_metadata(line, metadata)

        # Detect a new speaker
        detected = identify_speaker_line(line)

        if detected:

            save_current_speech()

            speaker_info, speech_start = detected

            speaker_id, next_id = get_or_create_speaker(
                speaker_info["name"],
                speakers,
                database,
                next_id
            )

            speaker_counts[speaker_info["name"]] += 1

            speech_id, source_id = create_speech_id(
                source_file,
                line_number,
                speaker_id
            )

            role = normalize_name(
                speaker_info["role"]
            )

            role_description = normalize_name(
                speaker_info["role_description"]
            )

            is_president = role == "ΠΡΟΕΔΡΟΣ"

            is_minister = (
                "ΥΠΟΥΡΓΟΣ" in role_description
                or "ΥΠΟΥΡΓΟΣ" in role
            )

            period = metadata["period"]
            session = metadata["session"]
            meeting = metadata["meeting"]

            sitting = (
                f"{period or 'UNKNOWN'}-"
                f"{session or 'UNKNOWN'}-"
                f"{meeting or 'UNKNOWN'}"
            )

            current_speech = {
                "ID": speech_id,
                "Date": metadata["date"],
                "Body": BODY,
                "Term": (
                    f"{period} Περίοδος"
                    if period else None
                ),
                "Session": session,
                "Meeting": meeting,
                "Sitting": sitting,
                "Speaker_ID": speaker_id,
                "Procedural": None,
                "MP": None,
                "Minister": True if is_minister else None,
                "President": is_president,
                "Party": None,
                "Party_Orientation": None,
                "Party_Status": None,
                "Language": LANGUAGE,
                "Country": COUNTRY,
                "Source": SOURCE,
                "Source_ID": source_id,
                "Source_Topic": None,
                "Source_File": source_file,
                "Text": None
            }

            speech_text = [speech_start]

        elif current_speech is not None:

            # Continuation of the current speaker's speech
            speech_text.append(line)

    # Save the final speech in the file
    save_current_speech()

    return speeches, next_id


# ============================================================
# 8. MAIN FUNCTION
# ============================================================

def main():

    speakers = load_speakers()

    database = create_speaker_database(speakers)

    next_id = next_speaker_id(speakers)

    all_speeches = []

    speaker_counts = Counter()

    # Process all yearly TXT files in chronological order
    files = sorted(
        file for file in INPUT_DIR.glob("*.txt")
        if re.match(r"^\d{4}", file.name)
    )

    #run it only for one file first
    #files= [INPUT_DIR / "1989.txt"]

    if not files:
        print("No TXT files found.")
        return

    for file in files:

        print(f"Processing {file.name}...")

        speeches, next_id = process_file(
            file,
            speakers,
            database,
            next_id,
            speaker_counts
        )

        all_speeches.extend(speeches)

        print(
            f"  Extracted {len(speeches)} speeches."
        )

    # Save speakers
    with SPEAKERS_FILE.open(
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            speakers,
            f,
            ensure_ascii=False,
            indent=4
        )

    # Save speeches
    with SPEECHES_FILE.open(
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            all_speeches,
            f,
            ensure_ascii=False,
            indent=4
        )

    # Create a speaker review file
    with REVIEW_FILE.open(
        "w",
        encoding="utf-8"
    ) as f:

        for speaker in sorted(
            speakers,
            key=lambda s: s["Name"]
        ):

            count = speaker_counts.get(
                speaker["Name"],
                0
            )

            f.write(
                f'{speaker["Speaker_ID"]} | '
                f'{speaker["Name"]} | '
                f'{count} speeches in this run\n'
            )

    print("\nConversion completed.")

    print(f"Speakers: {len(speakers)}")
    print(f"Speeches: {len(all_speeches)}")

    print(f"\nSaved: {SPEAKERS_FILE}")
    print(f"Saved: {SPEECHES_FILE}")
    print(f"Saved: {REVIEW_FILE}")


if __name__ == "__main__":
    main()
