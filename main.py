"""
main.py - menu for the Pharmacy Customer Registration program.
Run with:  python main.py
"""
import register


def show_medicines():
    print("\nAvailable medicines:")
    for i, name in enumerate(register.MEDICINE_LIST, start=1):
        kind = "Prescription-only" if register.MEDICINES[name] else "Over the counter"
        print("  %d. %-20s (%s)" % (i, name, kind))


def register_customer():
    """Feature 1-4: collect details, check every field, show reasons, save if valid."""
    print("\n--- New Customer Registration ---")
    name = input("Customer name          : ")
    mobile = input("Mobile number (10 digit): ")
    age = input("Age                    : ")
    show_medicines()
    choice = input("Medicine number         : ")
    rx_number = input("Prescription no. (RX123456, blank if not needed): ")

    reasons, medicine = register.validate_all(name, mobile, age, choice, rx_number)
    if reasons:
        print("\nREGISTRATION REJECTED. Reason(s):")
        for r in reasons:
            print("  x", r)
        return
    cid = register.save_customer(name, mobile, age, medicine, rx_number)
    print("\nREGISTRATION SUCCESSFUL. Customer ID:", cid)


def view_customers():
    customers = register.load_customers()
    if not customers:
        print("\nNo customers registered yet.")
        return
    print("\n%-5s %-18s %-11s %-4s %-19s %-4s %-9s" %
          ("ID", "Name", "Mobile", "Age", "Medicine", "Type", "Rx No."))
    print("-" * 76)
    for c in customers:
        print("%-5s %-18s %-11s %-4s %-19s %-4s %-9s" %
              (c["id"], c["name"], c["mobile"], c["age"], c["medicine"], c["type"], c["rx"]))
    print("Total customers:", len(customers))


def search_customer():
    mobile = input("\nEnter mobile number to search: ").strip()
    for c in register.load_customers():
        if c["mobile"] == mobile:
            print("Found:", c["id"], "|", c["name"], "|", c["medicine"], "|", c["type"])
            return
    print("No customer found with that mobile number.")


def main():
    while True:
        print("\n===== PHARMACY CUSTOMER REGISTRATION =====")
        print("1. Register new customer")
        print("2. View all customers")
        print("3. Search by mobile number")
        print("4. Exit")
        try:
            choice = input("Enter your choice (1-4): ").strip()
            if choice == "1":
                register_customer()
            elif choice == "2":
                view_customers()
            elif choice == "3":
                search_customer()
            elif choice == "4":
                print("Thank you. Goodbye!")
                break
            else:
                print("Invalid choice. Please enter a number from 1 to 4.")
        except (EOFError, KeyboardInterrupt):
            print("\nInput closed. Exiting safely.")
            break
        except Exception as e:                      # last safety net: never crash
            print("Unexpected problem:", e)


if __name__ == "__main__":
    main()