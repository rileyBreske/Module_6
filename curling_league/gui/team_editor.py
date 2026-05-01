from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QListWidget, QListWidgetItem,
    QLineEdit, QPushButton, QLabel, QMessageBox, QDialogButtonBox,
)

from curling_league.team_member import TeamMember
from curling_league.league_database import LeagueDatabase
from curling_league.league_exceptions import DuplicateEmail, DuplicateOid


class TeamEditorDialog(QDialog):
    """Modal dialog for editing members of a single team."""

    def __init__(self, team, parent=None):
        super().__init__(parent)
        self.team = team
        self.setWindowTitle(f"Edit Team: {team.name}")
        self.resize(480, 400)
        self._build_ui()
        self._refresh_list()

    def _build_ui(self):
        layout = QVBoxLayout(self)

        layout.addWidget(QLabel(f"<b>Team:</b> {self.team.name}"))
        layout.addWidget(QLabel("Members:"))

        self.list_widget = QListWidget()
        layout.addWidget(self.list_widget)

        # Input fields
        input_layout = QHBoxLayout()
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Member name")
        self.email_edit = QLineEdit()
        self.email_edit.setPlaceholderText("Member email")
        input_layout.addWidget(self.name_edit)
        input_layout.addWidget(self.email_edit)
        layout.addLayout(input_layout)

        # Action buttons
        btn_layout = QHBoxLayout()
        add_btn = QPushButton("Add Member")
        update_btn = QPushButton("Update Member")
        delete_btn = QPushButton("Delete Member")
        add_btn.clicked.connect(self._add_member)
        update_btn.clicked.connect(self._update_member)
        delete_btn.clicked.connect(self._delete_member)
        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(update_btn)
        btn_layout.addWidget(delete_btn)
        layout.addLayout(btn_layout)

        # Populate fields when selection changes
        self.list_widget.currentItemChanged.connect(self._on_selection_changed)

        # Close button
        close_box = QDialogButtonBox(QDialogButtonBox.Close)
        close_box.rejected.connect(self.reject)
        layout.addWidget(close_box)

    def _refresh_list(self):
        self.list_widget.clear()
        for member in self.team.members:
            item = QListWidgetItem(str(member))
            item.setData(256, member)  # Qt.UserRole = 256
            self.list_widget.addItem(item)

    def _on_selection_changed(self, current, _previous):
        if current is None:
            return
        member = current.data(256)
        self.name_edit.setText(member.name)
        self.email_edit.setText(member.email or "")

    def _selected_member(self):
        item = self.list_widget.currentItem()
        if item is None:
            QMessageBox.warning(self, "No selection", "Please select a member.")
            return None
        return item.data(256)

    def _add_member(self):
        name = self.name_edit.text().strip()
        email = self.email_edit.text().strip()
        if not name:
            QMessageBox.warning(self, "Missing name", "Please enter a member name.")
            return
        db = LeagueDatabase.instance()
        member = TeamMember(db.next_oid(), name, email or None)
        try:
            self.team.add_member(member)
        except DuplicateEmail as e:
            QMessageBox.warning(self, "Duplicate email", str(e))
            return
        except DuplicateOid as e:
            QMessageBox.critical(self, "Error", str(e))
            return
        self.name_edit.clear()
        self.email_edit.clear()
        self._refresh_list()

    def _update_member(self):
        member = self._selected_member()
        if member is None:
            return
        name = self.name_edit.text().strip()
        email = self.email_edit.text().strip()
        if not name:
            QMessageBox.warning(self, "Missing name", "Please enter a member name.")
            return
        # Check for duplicate email among OTHER members
        new_email = email or None
        if new_email:
            for m in self.team.members:
                if m is not member and m.email and m.email.lower() == new_email.lower():
                    QMessageBox.warning(self, "Duplicate email",
                                        f"Another member already has the email '{new_email}'.")
                    return
        member.name = name
        member.email = new_email
        self._refresh_list()

    def _delete_member(self):
        member = self._selected_member()
        if member is None:
            return
        confirm = QMessageBox.question(
            self, "Delete member",
            f"Remove '{member.name}' from {self.team.name}?",
            QMessageBox.Yes | QMessageBox.No,
        )
        if confirm == QMessageBox.Yes:
            self.team.remove_member(member)
            self.name_edit.clear()
            self.email_edit.clear()
            self._refresh_list()
