import csv
import os
from functools import wraps

DATA_FILE = "contacts.csv"
FIELDNAMES = ["name", "phone", "email", "address"]

def handle_errors(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            print(f"Error in {func.__name__}: {e}")
            return None
    return wrapper

def require_contacts(func):
    @wraps(func)
    def wrapper(contacts, *args, **kwargs):
        if not contacts:
            print("No contacts available. Please add a contact first.")
            return None
        return func(contacts, *args, **kwargs)
    return wrapper

@handle_errors
def load_contacts():
    if not os.path.exists(DATA_FILE):
        return []
    contacts = []
    with open(DATA_FILE, "r", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            contacts.append(row)
    return contacts

@handle_errors
def save_contacts(contacts):
    with open(DATA_FILE, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(contacts)
    print("Contacts saved successfully!")

def get_contact_index(contacts, name_query):
    matches = []
    for i, contact in enumerate(contacts):
        if contact['name'].lower() == name_query.lower():
            matches.append(i) 

    if not matches:
        print("No contact found with that name.")
        return None

    if len(matches) == 1:
        return matches[0]

    print(f"\nFound {len(matches)} people named '{name_query}'. Please select the correct one:")
    print(f"{'No.':<4} | {'Phone':<15} | {'Email':<25} | {'Address'}")
    print("-" * 80)
    
    for i, original_index in enumerate(matches):
        c = contacts[original_index]
        email_display = c.get('email', '') 
        print(f"{i + 1:<4} | {c['phone']:<15} | {email_display:<25} | {c['address']}")
    
    try:
        selection = int(input("\nEnter the number (No.) of the person you want: "))
        if 1 <= selection <= len(matches):
            return matches[selection - 1]
        else:
            print("Invalid selection.")
            return None
    except ValueError:
        print("Invalid input. Please enter a number.")
        return None

@handle_errors
def add_contact(contacts):
    print("\n--- ADD NEW CONTACT ---")
    name = input("Enter Name: ").strip()
    phone = input("Enter Phone Number: ").strip()
    email = input("Enter Email: ").strip()
    address = input("Enter Address: ").strip()

    new_contact = {
        "name": name,
        "phone": phone,
        "email": email,
        "address": address
    }

    contacts.append(new_contact)
    save_contacts(contacts)
    print(f"Contact '{name}' added successfully!")

@require_contacts
@handle_errors
def view_contacts(contacts):
    print("\n--- ALL CONTACTS ---")
    print(f"{'Name':<20} | {'Phone':<15} | {'Email':<25} | {'Address'}")
    print("-" * 90)
    for contact in contacts:
        name = contact.get('name', '')
        phone = contact.get('phone', '')
        email = contact.get('email', '')
        address = contact.get('address', '')
        print(f"{name:<20} | {phone:<15} | {email:<25} | {address}")

@require_contacts
@handle_errors
def search_contact(contacts):
    print("\n--- SEARCH CONTACT ---")
    search_term = input("Enter Name to search: ").strip().lower()
    
    found_count = 0
    for contact in contacts:
        if search_term in contact['name'].lower():
            if found_count == 0:
                print(f"\n{'Name':<20} | {'Phone':<15} | {'Email':<25} | {'Address'}")
                print("-" * 90)
            
            print(f"{contact['name']:<20} | {contact['phone']:<15} | {contact.get('email', ''):<25} | {contact['address']}")
            found_count += 1
            
    if found_count == 0:
        print("No contact found with that name.")
    elif found_count > 1:
        print(f"\n(Found {found_count} contacts matching '{search_term}')")

@require_contacts
@handle_errors
def update_contact(contacts):
    print("\n--- UPDATE CONTACT ---")
    name_query = input("Enter the Name of the contact to update: ").strip()
    
    target_index = get_contact_index(contacts, name_query)
    
    if target_index is not None:
        contact = contacts[target_index]
        print(f"\nUpdating: {contact['name']}")
        
        new_phone = input(f"Enter New Phone ({contact['phone']}): ").strip()
        new_email = input(f"Enter New Email ({contact.get('email', '')}): ").strip()
        new_address = input(f"Enter New Address ({contact['address']}): ").strip()

        if new_phone: contact['phone'] = new_phone
        if new_email: contact['email'] = new_email
        if new_address: contact['address'] = new_address

        save_contacts(contacts)
        print("Contact updated successfully!")

@require_contacts
@handle_errors
def delete_contact(contacts):
    print("\n--- DELETE CONTACT ---")
    name_query = input("Enter the Name of the contact to delete: ").strip()
    
    target_index = get_contact_index(contacts, name_query)
    
    if target_index is not None:
        contact = contacts[target_index]
        confirm = input(f"Are you sure you want to delete {contact['name']}? (y/n): ").lower()
        if confirm == 'y':
            del contacts[target_index]
            save_contacts(contacts)
            print("Contact deleted.")
        else:
            print("Deletion cancelled.")

def main():
    contacts = load_contacts()
    
    while True:
        print("\n=== CONTACT BOOK MENU ===")
        print("1. Add Contact")
        print("2. View All Contacts")
        print("3. Search Contact")
        print("4. Update Contact")
        print("5. Delete Contact")
        print("6. Exit")
        
        choice = input("Enter your choice (1-6): ")

        if choice == '1':
            add_contact(contacts)
        elif choice == '2':
            view_contacts(contacts)
        elif choice == '3':
            search_contact(contacts)
        elif choice == '4':
            update_contact(contacts)
        elif choice == '5':
            delete_contact(contacts)
        elif choice == '6':
            print("Exiting. Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()