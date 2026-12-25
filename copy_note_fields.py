from aqt.utils import showInfo
from aqt import mw, gui_hooks
from aqt.browser import Browser
from anki.notes import Note, NoteId
from aqt.qt import *
from .base_dialog_ui import BaseDialogUi
from .custom_selection_combo_box import CustomSelectionComboBox


class CopyNoteFields:
    def __init__(self):
        # add "Copy Fields" button to browser "Notes" dropdown
        gui_hooks.browser_menus_did_init.append(self._add_to_browser)

    def _add_to_browser(self, browser: Browser):
        """create action and add it to the browser 'Notes' dropdown"""
        action = QAction("Copy Note Fields", browser)
        action.triggered.connect(lambda: self._open_dialog(browser))
        browser.form.menu_Notes.addAction(action)

    def _open_dialog(self, browser: Browser):
        selected_note_ids: list[NoteId] = list(browser.selectedNotes())
        # check whether 2 notes are selected
        if len(selected_note_ids) != 2:
            showInfo("Please select two notes")
            return

        dialog = self.CopyNoteFieldsDialog(browser, selected_note_ids)
        dialog.resize(50, 1)
        dialog.exec()

    class CopyNoteFieldsDialog(BaseDialogUi):
        def __init__(self, parent: Browser, selected_note_ids: list[NoteId]):
            # initialize QDialog
            super().__init__(parent)
            # initialize UI elements from base dialog
            self._setup_ui()
            # list to keep track of added combo boxes
            self.extra_field_copy_combo_box_list: list[tuple[QComboBox, QComboBox]] = []

            # connect signals
            self.add_new_field_button.clicked.connect(
                self._add_new_field_button_clicked
            )
            self.add_new_field_button.clicked.connect(
                self._copy_to_all_check_box_changed_event
            )
            self.copy_button.clicked.connect(self._copy_button_clicked)
            self.cancel_button.clicked.connect(self._cancel_button_clicked)
            self.copy_to_all_check_box.stateChanged.connect(
                self._copy_to_all_check_box_changed_event
            )
            self.initial_source_copy_combo_box.currentIndexChanged.connect(
                self._copy_to_all_check_box_changed_event
            )
            self.source_selection_combo_box.currentIndexChanged.connect(
                lambda: self._source_target_selection_combo_box_changed_event(
                    self.source_selection_combo_box
                )
            )
            self.target_selection_combo_box.currentIndexChanged.connect(
                lambda: self._source_target_selection_combo_box_changed_event(
                    self.target_selection_combo_box
                )
            )
            self.finished.connect(self._cleanup_dialog)
            self.rejected.connect(self._cleanup_dialog)
            self.accepted.connect(self._cleanup_dialog)

            """open dialog and perform setup (get selected notes and setup combo boxes)"""
            # temporarily block combo box signals to prevent unwanted signal emit
            self.source_selection_combo_box.blockSignals(True)
            self.target_selection_combo_box.blockSignals(True)

            # add selected notes to a list, then assign it to the source/target combo box
            self.selected_notes: list[Note] = [
                mw.col.get_note(selected_note_ids[0]),
                mw.col.get_note(selected_note_ids[1])
            ]
            self.source_selection_combo_box.set_bound_note(self.selected_notes[0])
            self.source_selection_combo_box.set_source(True)
            self.target_selection_combo_box.set_bound_note(self.selected_notes[1])

            # display the first field's value of the note type in the combo box, and set initial index
            self.source_selection_combo_box.addItems([
                self.selected_notes[0].values()[0],
                self.selected_notes[1].values()[0]
            ])
            self.target_selection_combo_box.addItems([
                self.selected_notes[0].values()[0],
                self.selected_notes[1].values()[0]
            ])
            self.source_selection_combo_box.setCurrentIndex(0)
            self.target_selection_combo_box.setCurrentIndex(1)

            # add all available fields for the given notes into the combo box, then set the initial index
            self.initial_source_copy_combo_box.addItems(
                self.source_selection_combo_box.get_bound_note().keys()
            )
            self.initial_target_copy_combo_box.addItems(
                self.target_selection_combo_box.get_bound_note().keys()
            )

            # unblock signals and display the combo box with exec()
            self.source_selection_combo_box.blockSignals(False)
            self.target_selection_combo_box.blockSignals(False)

        def _source_target_selection_combo_box_changed_event(self, sender: CustomSelectionComboBox):
            """
            whenever either the source/target selection combo box changes, automatically
            change the index of the other combo box, as well as reassigning the notes
            accordingly
            """
            # temporarily block signals to prevent unwanted signal emit
            self.source_selection_combo_box.blockSignals(True)
            self.target_selection_combo_box.blockSignals(True)

            sender.invert_pair_selection()

            # check for differing note types (note this only checks for note type name)
            # get note type from both of the notes and compare them
            if sender.get_bound_note().note_type().get("name") != sender.get_combo_box_pair().get_bound_note().note_type().get("name"):
                source_note = None
                target_note = None
                if sender.is_source():
                    source_note = sender.get_bound_note()
                    target_note = sender.get_combo_box_pair().get_bound_note()
                else:
                    source_note = sender.get_combo_box_pair().get_bound_note()
                    target_note = sender.get_bound_note()

                # clear combo boxes and add the new fields
                self.initial_source_copy_combo_box.clear()
                self.initial_target_copy_combo_box.clear()
                self.initial_source_copy_combo_box.addItems(source_note.keys())
                self.initial_target_copy_combo_box.addItems(target_note.keys())

                # do the same for the additional combo boxes
                for (source_field_combo_box, target_field_combo_box) in self.extra_field_copy_combo_box_list:
                    source_field_combo_box.clear()
                    target_field_combo_box.clear()
                    source_field_combo_box.addItems(source_note.keys())
                    target_field_combo_box.addItems(target_note.keys())

            # re-enable signals after operation
            self.source_selection_combo_box.blockSignals(False)
            self.target_selection_combo_box.blockSignals(False)
            # TODO check for differing note types when changing selection field item

        def _add_new_field_button_clicked(self):
            """
            Add additional source/target combo boxes
            """
            # create new combo boxes and add the fields of the note to it
            source_field_combo_box = QComboBox()
            target_field_combo_box = QComboBox()
            source_field_combo_box.addItems(self.source_selection_combo_box.get_bound_note().keys())
            target_field_combo_box.addItems(self.target_selection_combo_box.get_bound_note().keys())
            # horizontal_spacer = QSpacerItem(40, 1, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

            # add the newly created combo boxes to a list to keep track of them
            self.extra_field_copy_combo_box_list.append((source_field_combo_box, target_field_combo_box))

            # add the new combo boxes to a layout
            self.additional_fields_layout.addWidget(source_field_combo_box, len(self.extra_field_copy_combo_box_list), 1, 1, 1)
            self.additional_fields_layout.addItem(QSpacerItem(40, 1, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum), len(self.extra_field_copy_combo_box_list), 2, 1, 1)
            self.additional_fields_layout.addWidget(target_field_combo_box, len(self.extra_field_copy_combo_box_list), 3, 1, 1)
            # self._copy_to_all_check_box_changed_event()

        def _copy_to_all_check_box_changed_event(self):
            """
            check whether the checkbox is checked and set & enable/disable the additional
            source combo boxes accordingly
            """
            if self.copy_to_all_check_box.isChecked():
                for (source_field_combo_box, _) in self.extra_field_copy_combo_box_list:
                    source_field_combo_box.setCurrentIndex(self.initial_source_copy_combo_box.currentIndex())
                    source_field_combo_box.setEnabled(False)
            else:
                for (source_field_combo_box, _) in self.extra_field_copy_combo_box_list:
                    source_field_combo_box.setEnabled(True)

        def _copy_button_clicked(self):
            """
            check the combo boxes and copy the selected field values from the source to
            target note, then close the dialog when completed
            """
            source_note = self.source_selection_combo_box.get_bound_note()
            target_note = self.target_selection_combo_box.get_bound_note()
            target_note_fields_list = target_note.keys()
            source_idx = self.initial_source_copy_combo_box.currentIndex()
            target_idx = self.initial_target_copy_combo_box.currentIndex()
            initial_source_value = source_note.values()[source_idx]

            # check the initial combo box only
            if self.copy_mode_combo_box.currentText() == "Replace":
                # modify note data with variable["field_name"]
                target_note[target_note_fields_list[target_idx]] = initial_source_value
            elif self.copy_mode_combo_box.currentText() == "Add Before":
                target_note[target_note_fields_list[target_idx]] = initial_source_value + target_note[target_note_fields_list[target_idx]]
            elif self.copy_mode_combo_box.currentText() == "Add After":
                target_note[target_note_fields_list[target_idx]] += initial_source_value

            # then, check the additional combo boxes
            for (source_field_combo_box, target_field_combo_box) in self.extra_field_copy_combo_box_list:
                source_idx = source_field_combo_box.currentIndex()
                target_idx = target_field_combo_box.currentIndex()
                if self.copy_mode_combo_box.currentText() == "Replace":
                    target_note[target_note_fields_list[target_idx]] = source_note.values()[source_idx]
                elif self.copy_mode_combo_box.currentText() == "Add Before":
                    target_note[target_note_fields_list[target_idx]] = source_note.values()[source_idx] + target_note[target_note_fields_list[target_idx]]
                elif self.copy_mode_combo_box.currentText() == "Add After":
                    target_note[target_note_fields_list[target_idx]] += source_note.values()[source_idx]

            mw.col.update_note(target_note)
            showInfo("Operation Successful")
            self.close()

        def _cancel_button_clicked(self):
            self.close()

        def _cleanup_dialog(self):
            # clear combo boxes
            self.source_selection_combo_box.clear()
            self.target_selection_combo_box.clear()
            self.initial_source_copy_combo_box.clear()
            self.initial_target_copy_combo_box.clear()
            self.extra_field_copy_combo_box_list.clear()

            # delete the additional combo boxes in the additional fields layout
            while self.additional_fields_layout.count():
                item = self.additional_fields_layout.takeAt(0)
                widget = item.widget()
                if widget is not None:
                    widget.deleteLater()
            # clear layout cache
            self.additional_fields_layout.invalidate()
            # update the layout to reflect changes (removal of all widgets inside it)
            self.additional_fields_layout.update()

        def close(self):
            self._cleanup_dialog()
            super().close()
