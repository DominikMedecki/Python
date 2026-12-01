from getpass import getpass

print("Welcome to your password security auditor!")

user_password = getpass("Enter a password: ")
security_score = 0
has_uppercase = any(character.isupper() for character in user_password)
has_lowercase = any(character.islower() for character in user_password)
has_number = any(character.isdigit() for character in user_password)
has_special_character = any(not character.isalnum() and not character.isspace() for character in user_password)
password_length = len(user_password)

if password_length == 0:
    print("Password cannot be empty")
else:
    if password_length >= 12 and has_uppercase and has_lowercase and has_number and has_special_character:
        print("Password meets complexity requirements")
    else:
        print("Password does not meet complexity requirements")

    if password_length < 8:
        print("Weak password warning")
    elif password_length >= 12 and has_uppercase and has_lowercase and has_number and has_special_character:
        print("Strong password")
    else:
        print("Moderate password")

    if not has_uppercase:
        print("Add an uppercase letter")

    if not has_lowercase:
        print("Add a lowercase letter")

    if not has_number:
        print("Add a number")

    if not has_special_character:
        print("Add a special character")

    if password_length < 12:
        print("Password should contain at least 12 characters")

    if password_length >= 12:
        security_score += 1
    if has_uppercase:
        security_score += 1
    if has_special_character:
        security_score += 1
    if has_lowercase:
        security_score += 1
    if has_number:
        security_score += 1

    if security_score in [0, 1]:
        print(f"Complexity score: {security_score}/5 - Very Weak")
    elif security_score in [2, 3]:
        print(f"Complexity score: {security_score}/5 - Needs Improvement")
    elif security_score == 4:
        print(f"Complexity score: {security_score}/5 - Good")
    else:
        print(f"Complexity score: {security_score}/5 - Excellent")
    print(f"Password length: {password_length}")
