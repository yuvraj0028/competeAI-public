class WaitlistUtils:

    @staticmethod
    def mask_email(email: str) -> str:
        if not email or "@" not in email: return email
        user, domain = email.split("@", 1)
        if len(user) <= 2: return f"***@{domain}"
        return f"{user[0]}***{user[-1]}@{domain}"

