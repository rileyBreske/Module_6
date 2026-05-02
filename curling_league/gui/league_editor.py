from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QListWidget, QListWidgetItem,
    QLineEdit, QPushButton, QLabel, QMessageBox, QDialogButtonBox,
    QFileDialog,
)

from curling_league.team import Team
from curling_league.league_database import LeagueDatabase
from curling_league.league_exceptions import DuplicateOid
from curling_league.gui.team_editor import TeamEditorDialog


class LeagueEditorDialog(QDialog):
    """Modal dialog for editing teams within a single league."""

    def __init__(self, league, parent=None):
        super().__init__(parent)
        self.league = league
        self.setWindowTitle(f"Edit League: {league.name}")
        self.resize(520, 440)
        self._build_ui()
        self._refresh_list()

    def _build_ui(self):
        layout = QVBoxLayout(self)

        layout.addWidget(QLabel(f"<b>League:</b> {self.league.name}"))
        layout.addWidget(QLabel("Teams:"))

        self.list_widget = QListWidget()
        self.list_widget.itemDoubleClicked.connect(self._edit_team)
        layout.addWidget(self.list_widget)

        # Inline add row
        add_row = QHBoxLayout()
        self.team_name_edit = QLineEdit()
        self.team_name_edit.setPlaceholderText("New team name")
        add_team_btn = QPushButton("Add Team")
        add_team_btn.clicked.connect(self._add_team)
        add_row.addWidget(self.team_name_edit)
        add_row.addWidget(add_team_btn)
        layout.addLayout(add_row)

        # Edit / Delete buttons
        action_row = QHBoxLayout()
        edit_btn = QPushButton("Edit Team")
        delete_btn = QPushButton("Delete Team")
        edit_btn.clicked.connect(self._edit_team)
        delete_btn.clicked.connect(self._delete_team)
        action_row.addWidget(edit_btn)
        action_row.addWidget(delete_btn)
        layout.addLayout(action_row)

        # Import / Export buttons
        io_row = QHBoxLayout()
        import_btn = QPushButton("Import Teams (CSV)...")
        export_btn = QPushButton("Export Teams (CSV)...")
        import_btn.clicked.connect(self._import_teams)
        export_btn.clicked.connect(self._export_teams)
        io_row.addWidget(import_btn)
        io_row.addWidget(export_btn)
        layout.addLayout(io_row)

        close_box = QDialogButtonBox(QDialogButtonBox.Close)
        close_box.rejected.connect(self.reject)
        layout.addWidget(close_box)

    def _refresh_list(self):
        self.list_widget.clear()
        for team in self.league.teams:
            item = QListWidgetItem(str(team))
            item.setData(256, team)
            self.list_widget.addItem(item)

    def _selected_team(self):
        item = self.list_widget.currentItem()
        if item is None:
            QMessageBox.warning(self, "No selection", "Please select a team.")
            return None
        return item.data(256)

    def _add_team(self):
        name = self.team_name_edit.text().strip()
        if not name:
            QMessageBox.warning(self, "Missing name", "Please enter a team name.")
            return
        if self.league.team_named(name) is not None:
            QMessageBox.warning(self, "Duplicate team",
                                f"A team named '{name}' already exists in this league.")
            return
        db = LeagueDatabase.instance()
        team = Team(db.next_oid(), name)
        try:
            self.league.add_team(team)
        except DuplicateOid as e:
            QMessageBox.critical(self, "Error", str(e))
            return
        self.team_name_edit.clear()
        self._refresh_list()

    def _edit_team(self):
        team = self._selected_team()
        if team is None:
            return
        dialog = TeamEditorDialog(team, parent=self)
        dialog.exec_()
        self._refresh_list()

    def _delete_team(self):
        team = self._selected_team()
        if team is None:
            return
        confirm = QMessageBox.question(
            self, "Delete team",
            f"Remove team '{team.name}' from {self.league.name}?",
            QMessageBox.Yes | QMessageBox.No,
        )
        if confirm == QMessageBox.Yes:
            try:
                self.league.remove_team(team)
            except ValueError as e:
                QMessageBox.warning(self, "Cannot delete", str(e))
                return
            self._refresh_list()

    def _import_teams(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Import Teams CSV", "", "CSV Files (*.csv);;All Files (*)"
        )
        if not path:
            return
        db = LeagueDatabase.instance()
        try:
            db.import_league_teams(self.league, path)
        except Exception as e:
            QMessageBox.critical(self, "Import failed", str(e))
            return
        self._refresh_list()
        QMessageBox.information(self, "Import complete", "Teams imported successfully.")

    def _export_teams(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Export Teams CSV", f"{self.league.name}_teams.csv",
            "CSV Files (*.csv);;All Files (*)"
        )
        if not path:
            return
        db = LeagueDatabase.instance()
        try:
            db.export_league_teams(self.league, path)
        except Exception as e:
            QMessageBox.critical(self, "Export failed", str(e))
            return
        QMessageBox.information(self, "Export complete", f"Teams exported to:\n{path}")
