from .identified_object import IdentifiedObject


class Competition(IdentifiedObject):
    def __init__(self, oid, teams, location, datetime):
        super().__init__(oid)
        self._teams_competing = list(teams)
        self.location = location
        self.date_time = datetime

    @property
    def teams_competing(self):
        return self._teams_competing

    def send_email(self, emailer, subject, message):
        seen = set()
        recipients = []
        for team in self._teams_competing:
            for member in team.members:
                if member.email is not None and member not in seen:
                    seen.add(member)
                    recipients.append(member.email)
        emailer.send_plain_email(recipients, subject, message)

    def __str__(self):
        team_a = self._teams_competing[0]
        team_b = self._teams_competing[1]
        if self.date_time is not None:
            dt_str = self.date_time.strftime("%m/%d/%Y %H:%M")
            return f"Competition at {self.location} on {dt_str} with {team_a} vs. {team_b}"
        return f"Competition at {self.location} with {team_a} vs. {team_b}"
