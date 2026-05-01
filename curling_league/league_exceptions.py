class DuplicateOid(Exception):
    def __init__(self, oid):
        super().__init__(f"Duplicate oid: {oid}")
        self.oid = oid


class DuplicateEmail(Exception):
    def __init__(self, email):
        super().__init__(f"Duplicate email: {email}")
        self.email = email
