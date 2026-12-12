"""
register.py - data and validation logic for Pharmacy Customer Registration.
Project : S02-D14 Pharmacy Customer Registration with Validation
Data    : pharmacy.txt  (one customer per line, fields separated by '|')
"""
import re
import os

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pharmacy.txt")

# Medicine catalogue: name -> True if prescription-only (Rx), False if over-the-counter
MEDICINES = {
    "Paracetamol 500mg": False,
    "Cetirizine 10mg": False,
    "ORS Sachet": False,
    "Vitamin C 500mg": False,
    "Amoxicillin 500mg": True,
    "Azithromycin 500mg": True,
    "Metformin 500mg": True,
    "Atorvastatin 10mg": True,
}
MEDICINE_LIST = list(MEDICINES.keys())          # fixed order for the menu

MOBILE_PATTERN = re.compile(r"^[6-9]\d{9}$")     # 10 digits, first digit 6-9
NAME_PATTERN = re.compile(r"^[A-Za-z][A-Za-z .]{2,39}$")   # letters, spaces, dots; 3-40 chars
RX_PATTERN = re.compile(r"^RX\d{6}$")            # RX followed by 6 digits


# ---------------------------------------------------------------- validators
# Every validator returns "" when the value is valid, otherwise the exact reason.

def check_name(name):
    name = name.strip()
    if name == "":
        return "Name is empty."
    if not NAME_PATTERN.match(name):
        return "Name must be 3-40 characters with letters, spaces or dots only."
    return ""


def check_mobile(mobile):
    mobile = mobile.strip()
    if mobile == "":
        return "Mobile number is empty."
    if not mobile.isdigit():
        return "Mobile number must contain digits only."
    if len(mobile) != 10:
        return "Mobile number must have exactly 10 digits (you entered %d)." % len(mobile)
    if not MOBILE_PATTERN.match(mobile):
        return "Mobile number must start with 6, 7, 8 or 9."
    return ""


def check_age(age_text):
    try:
        age = int(age_text.strip())
    except ValueError:
        return "Age must be a whole number."
    if age < 1 or age > 120:
        return "Age must be between 1 and 120."
    return ""


def check_medicine(choice_text):
    """Returns (error_message, medicine_name). Choice is a menu number."""
    try:
        choice = int(choice_text.strip())
    except ValueError:
        return "Medicine choice must be a number from the list.", ""
    if choice < 1 or choice > len(MEDICINE_LIST):
        return "Medicine choice must be between 1 and %d." % len(MEDICINE_LIST), ""
    return "", MEDICINE_LIST[choice - 1]


def check_prescription(medicine, rx_number):
    """A prescription number is compulsory only for prescription-only medicines."""
    rx_number = rx_number.strip().upper()
    if MEDICINES.get(medicine, False):                 # Rx-only medicine
        if rx_number == "":
            return "%s is prescription-only: prescription number is required." % medicine
        if not RX_PATTERN.match(rx_number):
            return "Prescription number must look like RX followed by 6 digits (e.g. RX123456)."
    return ""


# ------------------------------------------------------------- file handling
def load_customers():
    """Read all saved customers; returns a list of dictionaries."""
    customers = []
    try:
        with open(DATA_FILE, "r") as f:
            for line in f:
                parts = line.strip().split("|")
                if len(parts) == 7:
                    customers.append({"id": parts[0], "name": parts[1], "mobile": parts[2],
                                      "age": parts[3], "medicine": parts[4],
                                      "type": parts[5], "rx": parts[6]})
    except FileNotFoundError:
        pass                                           # first run: no file yet
    except OSError as e:
        print("Could not read data file:", e)
    return customers


def mobile_exists(mobile):
    return any(c["mobile"] == mobile.strip() for c in load_customers())


def next_id():
    customers = load_customers()
    if not customers:
        return "C001"
    return "C%03d" % (int(customers[-1]["id"][1:]) + 1)


def save_customer(name, mobile, age, medicine, rx_number):
    """Append one valid customer to pharmacy.txt; returns the new customer id."""
    cid = next_id()
    med_type = "Rx" if MEDICINES[medicine] else "OTC"
    rx_number = rx_number.strip().upper() if MEDICINES[medicine] else "-"
    with open(DATA_FILE, "a") as f:
        f.write("|".join([cid, name.strip().title(), mobile.strip(), str(int(age)),
                          medicine, med_type, rx_number]) + "\n")
    return cid


def validate_all(name, mobile, age, choice, rx_number):
    """Run every check. Returns (list_of_reasons, medicine_name)."""
    reasons = []
    for err in (check_name(name), check_mobile(mobile), check_age(age)):
        if err:
            reasons.append(err)
    err, medicine = check_medicine(choice)
    if err:
        reasons.append(err)
    else:
        err = check_prescription(medicine, rx_number)
        if err:
            reasons.append(err)
    if not check_mobile(mobile) and mobile_exists(mobile):
        reasons.append("This mobile number is already registered.")
    return reasons, medicine