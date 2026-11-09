import re
import threading                      # NEW (import at the top)
import easyocr

_reader = None
_lock = threading.Lock()              # NEW (right below _reader)


def get_reader():
    # Load the OCR model once, only when first needed
    global _reader
    if _reader is None:
        _reader = easyocr.Reader(['en'], gpu=False)
    return _reader


CNIC_REGEX = re.compile(r'\b(\d{5})[-\s.]?(\d{7})[-\s.]?(\d)\b')
DATE_REGEX = re.compile(r'\b(\d{1,2})[-/.](\d{1,2})[-/.](\d{4})\b')

CNIC_WORDS = ["PAKISTAN", "IDENTITY", "NATIONAL", "CARD", "NADRA"]
BIRTH_WORDS = ["BIRTH", "CERTIFICATE", "REGISTRATION", "NADRA", "UNION COUNCIL", "GOVERNMENT"]


def count_words(text, words):
    return sum(1 for w in words if w in text)


def only_digits(value):
    return re.sub(r'\D', '', value or '')


def verify_document(file_path, doc_type, application=None):
    """Returns: 'Verified', 'Manual Review' or 'Not Verified'."""
    try:
        with _lock:                                            # NEW
            result = get_reader().readtext(file_path, detail=0)  # NEW (indented under the lock)
        text = " ".join(result).upper()
        print("OCR TEXT:", text)

        if not text.strip():
            return "Not Verified"          # nothing readable

        # ---------- CNIC (front side) ----------
        if doc_type == "CNIC":
            numbers = ["".join(m) for m in CNIC_REGEX.findall(text)]
            has_words = count_words(text, CNIC_WORDS) >= 2

            if not numbers:
                return "Not Verified"      # no CNIC number found
            if not has_words:
                return "Manual Review"     # number found but doesn't look like a CNIC

            if application and application.cnic:
                if only_digits(application.cnic) in numbers:
                    return "Verified"
                return "Manual Review"     # number differs from the form
            return "Verified"

        # ---------- Birth Certificate ----------
        if doc_type == "Birth Certificate":
            dates = {(int(d), int(m), int(y)) for d, m, y in DATE_REGEX.findall(text)}
            has_words = count_words(text, BIRTH_WORDS) >= 2

            if not dates and not has_words:
                return "Not Verified"
            if not dates or not has_words:
                return "Manual Review"

            if application and application.dob:
                dob = application.dob
                if (dob.day, dob.month, dob.year) in dates:
                    return "Verified"
                return "Manual Review"     # date differs from the form
            return "Verified"

        return "Manual Review"

    except Exception as e:
        print("VERIFICATION ERROR:", e)
        return "Manual Review"