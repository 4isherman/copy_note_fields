from aqt.qt import *
from .custom_selection_combo_box import CustomSelectionComboBox

class BaseDialogUi(QDialog):
    def _setup_ui(self):
        self.setWindowTitle("Copy Note Fields")
        self.resize(50, 1)

        self.top_group_box = QGroupBox()
        self.top_group_box.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)

        self.source_label = QLabel("Source:")
        self.target_label = QLabel("Target:")
        self.source_selection_combo_box = CustomSelectionComboBox()
        self.target_selection_combo_box = CustomSelectionComboBox()
        self.source_selection_combo_box.set_combo_box_pair(self.target_selection_combo_box)
        self.target_selection_combo_box.set_combo_box_pair(self.source_selection_combo_box)
        self.add_new_field_button = QPushButton("Add New Field")

        self.initial_source_copy_combo_box = QComboBox()
        self.initial_target_copy_combo_box = QComboBox()

        self.additional_fields_layout = QGridLayout()

        self.top_group_box_layout = QGridLayout(parent=self.top_group_box)
        self.top_group_box_layout.addWidget(self.source_label, 1, 1, 1, 1)
        self.top_group_box_layout.addWidget(self.target_label, 1, 3, 1, 1)
        self.top_group_box_layout.addWidget(self.source_selection_combo_box, 2, 1, 1, 1)
        self.arrow_label = QLabel("--->")
        self.arrow_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        self.horizontal_spacer = QSpacerItem(40, 1, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        self.top_group_box_layout.addWidget(self.arrow_label, 2, 2, 1, 1, Qt.AlignmentFlag.AlignHCenter)
        self.top_group_box_layout.addWidget(self.target_selection_combo_box, 2, 3, 1, 1)
        self.top_group_box_layout.addWidget(QLabel("Fields to Copy:"), 3, 2, 1, 1, Qt.AlignmentFlag.AlignHCenter)
        self.top_group_box_layout.addWidget(self.initial_source_copy_combo_box, 4, 1, 1, 1)
        self.top_group_box_layout.addItem(self.horizontal_spacer, 4, 2, 1, 1)
        self.top_group_box_layout.addWidget(self.initial_target_copy_combo_box, 4, 3, 1, 1)
        self.top_group_box_layout.addLayout(self.additional_fields_layout, 5, 1, 1, 3)
        self.top_group_box_layout.addWidget(self.add_new_field_button, 6, 1, 1, 3)

        self.main_dialog_layout = QVBoxLayout()
        self.main_dialog_layout.addWidget(self.top_group_box)

        self.bottom_layout = QGridLayout()
        self.copy_to_all_check_box = QCheckBox("Copy one field to all")
        self.match_source_target_fields_check_box = QCheckBox("Match Source and Target fields")
        self.bottom_layout.addWidget(self.copy_to_all_check_box, 1, 1, 1, 1)
        self.bottom_layout.addWidget(self.match_source_target_fields_check_box, 2, 1, 1, 1)
        self.copy_mode_combo_box = QComboBox()
        self.copy_mode_combo_box.addItems(["Replace", "Add Before", "Add After"])
        self.copy_mode_label = QLabel("Mode:")
        self.bottom_layout.addWidget(self.copy_mode_label, 3, 1, 1, 1)
        self.bottom_layout.addWidget(self.copy_mode_combo_box, 3, 2, 1, 1)
        self.copy_button = QPushButton("Copy")
        self.cancel_button = QPushButton("Cancel")
        self.bottom_layout.addWidget(self.copy_button, 4, 1, 1 ,1)
        self.bottom_layout.addWidget(self.cancel_button, 4, 2, 1, 1)
        self.main_dialog_layout.addLayout(self.bottom_layout)

        self.setLayout(self.main_dialog_layout)
