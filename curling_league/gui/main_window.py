from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QListWidget, QListWidgetItem, QLineEdit, QPushButton,
    QLabel, QMessageBox, QAction, QFileDialog,
)

from curling_league.league import League
from curling_league.league_database import LeagueDatabase
from curling_league.league_exceptions import DuplicateOid
from curling_league.gui.league_editor import LeagueEditorDialog


class MainWindow(QMainWindow):
    """Main application window — shows all leagues in the current database."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Curling League Manager")
        self.resize(500, 400)
        self._current_file = None
        self._build_menu()
        self._build_ui()
        self._refresh_list()

    # ------------------------------------------------------------------
    # Menu bar
    # ------------------------------------------------------------------
    def _build_menu(self):
        menu_bar = self.menuBar()
        file_menu = menu_bar.addMenu("File")

        load_action = QAction("Load Database...", self)
        load_action.setShortcut("Ctrl+O")
        load_action.triggered.connect(self._load_database)
        file_menu.addAction(load_action)

        save_action = QAction("Save Database", self)
        save_action.setShortcut("Ctrl+S")
        save_action.triggered.connect(self._save_database)
        file_menu.addAction(save_action)

        save_as_action = QAction("Save Database As...", self)
        save_as_action.setShortcut("Ctrl+Shift+S")
        save_as_action.triggered.connect(self._save_database_as)
        file_menu.addAction(save_as_action)

    # ------------------------------------------------------------------
    # Central widget
    # ------------------------------------------------------------------
    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        layout.addWidget(QLabel("Leagues:"))

        self.filter_edit = QLineEdit()
        self.filter_edit.setPlaceholderText("Filter leagues...")
        self.filter_edit.textChanged.connect(self._apply_filter)
        layout.addWidget(self.filter_edit)

        self.list_widget = QListWidget()
        self.list_widget.itemDoubleClicked.connect(self._edit_league)
        layout.addWidget(self.list_widget)

        # Inline add row
        add_row = QHBoxLayout()
        self.league_name_edit = QLineEdit()
        self.league_name_edit.setPlaceholderText("New league name")
        self.league_name_edit.returnPressed.connect(self._add_league)
        add_league_btn = QPushButton("Add League")
        add_league_btn.clicked.connect(self._add_league)
        add_row.addWidget(self.league_name_edit)
        add_row.addWidget(add_league_btn)
        layout.addLayout(add_row)

        # Edit / Delete buttons
        action_row = QHBoxLayout()
        edit_btn = QPushButton("Edit League")
        delete_btn = QPushButton("Delete League")
        edit_btn.clicked.connect(self._edit_league)
        delete_btn.clicked.connect(self._delete_league)
        action_row.addWidget(edit_btn)
        action_row.addWidget(delete_btn)
        layout.addLayout(action_row)

        # Load / Save shortcut buttons at bottom
        io_row = QHBoxLayout()
        load_btn = QPushButton("Load Database...")
        save_btn = QPushButton("Save Database")
        load_btn.clicked.connect(self._load_database)
        save_btn.clicked.connect(self._save_database)
        io_row.addWidget(load_btn)
        io_row.addWidget(save_btn)
        layout.addLayout(io_row)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def _refresh_list(self):
        self.list_widget.clear()
        db = LeagueDatabase.instance()
        total_teams = 0
        total_competitions = 0
        for league in db.leagues:
            item = QListWidgetItem(str(league))
            item.setData(256, league)
            self.list_widget.addItem(item)
            total_teams += len(league.teams)
            total_competitions += len(league.competitions)
        title = "Curling League Manager"
        if self._current_file:
            title += f" — {self._current_file}"
        self.setWindowTitle(title)
        league_count = len(db.leagues)
        self.statusBar().showMessage(
            f"{league_count} league{'s' if league_count != 1 else ''}  ·  "
            f"{total_teams} team{'s' if total_teams != 1 else ''}  ·  "
            f"{total_competitions} competition{'s' if total_competitions != 1 else ''}"
        )

    def _apply_filter(self, text):
        text = text.strip().lower()
        for i in range(self.list_widget.count()):
            item = self.list_widget.item(i)
            item.setHidden(text not in item.data(256).name.lower())

    def _selected_league(self):
        item = self.list_widget.currentItem()
        if item is None:
            QMessageBox.warning(self, "No selection", "Please select a league.")
            return None
        return item.data(256)

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------
    def _add_league(self):
        name = self.league_name_edit.text().strip()
        if not name:
            QMessageBox.warning(self, "Missing name", "Please enter a league name.")
            return
        db = LeagueDatabase.instance()
        if db.league_named(name) is not None:
            QMessageBox.warning(self, "Duplicate league",
                                f"A league named '{name}' already exists.")
            return
        league = League(db.next_oid(), name)
        try:
            db.add_league(league)
        except DuplicateOid as e:
            QMessageBox.critical(self, "Error", str(e))
            return
        self.league_name_edit.clear()
        self._refresh_list()

    def _edit_league(self):
        league = self._selected_league()
        if league is None:
            return
        dialog = LeagueEditorDialog(league, parent=self)
        dialog.exec_()
        self._refresh_list()

    def _delete_league(self):
        league = self._selected_league()
        if league is None:
            return
        confirm = QMessageBox.question(
            self, "Delete league",
            f"Delete league '{league.name}' and all its teams?",
            QMessageBox.Yes | QMessageBox.No,
        )
        if confirm == QMessageBox.Yes:
            LeagueDatabase.instance().remove_league(league)
            self._refresh_list()

    def _load_database(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Load Database", "", "Database Files (*.db);;All Files (*)"
        )
        if not path:
            return
        LeagueDatabase.load(path)
        self._current_file = path
        self._refresh_list()

    def _save_database(self):
        if self._current_file is None:
            self._save_database_as()
            return
        try:
            LeagueDatabase.instance().save(self._current_file)
        except Exception as e:
            QMessageBox.critical(self, "Save failed", str(e))
            return
        QMessageBox.information(self, "Saved", f"Database saved to:\n{self._current_file}")

    def _save_database_as(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Save Database As", "league.db",
            "Database Files (*.db);;All Files (*)"
        )
        if not path:
            return
        self._current_file = path
        self._save_database()
