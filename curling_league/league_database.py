import csv
import os
import pickle

from .league import League
from .team import Team
from .team_member import TeamMember


class LeagueDatabase:
    """Singleton managing a collection of curling leagues.

    Use LeagueDatabase.instance() to get the shared instance.
    Use LeagueDatabase.load(file_name) to restore a saved database.
    """

    _sole_instance = None

    @classmethod
    def instance(cls):
        if cls._sole_instance is None:
            cls._sole_instance = LeagueDatabase()
        return cls._sole_instance

    @classmethod
    def load(cls, file_name):
        """Load a LeagueDatabase from file_name (pickle). Falls back to .backup, then empty."""
        try:
            with open(file_name, "rb") as f:
                cls._sole_instance = pickle.load(f)
        except Exception as e:
            print(f"Could not load '{file_name}': {e}")
            backup = file_name + ".backup"
            try:
                with open(backup, "rb") as f:
                    cls._sole_instance = pickle.load(f)
            except Exception as e2:
                print(f"Could not load backup '{backup}': {e2}")
                cls._sole_instance = LeagueDatabase()

    def __init__(self):
        self._leagues = []
        self._last_oid = 0

    @property
    def leagues(self):
        return self._leagues

    def add_league(self, league):
        self._leagues.append(league)

    def remove_league(self, league):
        if league in self._leagues:
            self._leagues.remove(league)

    def league_named(self, name):
        for league in self._leagues:
            if league.name == name:
                return league
        return None

    def next_oid(self):
        self._last_oid += 1
        return self._last_oid

    def save(self, file_name):
        """Save database to file_name (pickle). Backs up any existing file first."""
        if os.path.exists(file_name):
            os.rename(file_name, file_name + ".backup")
        try:
            with open(file_name, "wb") as f:
                pickle.dump(self, f)
        except Exception as e:
            print(f"Could not save database to '{file_name}': {e}")

    def import_league_teams(self, league, file_name):
        """Import teams and members from a CSV file into league.

        CSV format: header row, then columns: team name, member name, member email
        """
        with open(file_name, newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            next(reader)  # skip header
            for row in reader:
                team_name, member_name, member_email = row[0].strip(), row[1].strip(), row[2].strip()
                team = league.team_named(team_name)
                if team is None:
                    team = Team(self.next_oid(), team_name)
                    league.add_team(team)
                member = TeamMember(self.next_oid(), member_name, member_email)
                team.add_member(member)

    def export_league_teams(self, league, file_name):
        """Export all teams and members of league to a CSV file.

        CSV format: header row, then columns: Team name, Member name, Member email
        """
        with open(file_name, "w", newline="", encoding="utf-8") as f:
            f.write("Team name, Member name, Member email\r\n")
            writer = csv.writer(f)
            for team in league.teams:
                for member in team.members:
                    writer.writerow([team.name, member.name, member.email])
