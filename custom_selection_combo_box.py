from aqt import QComboBox
from anki.notes import Note

class CustomSelectionComboBox(QComboBox):
    """
    custom combo box class to simplify inverting combo box pair index by assigning a
    combo box pair as well as an Anki Note
    """
    def __init__(self):
        super().__init__()
        self._combo_box_pair = None
        self._bound_note = None
        self._is_source = False

    def invert_pair_selection(self):
        """change the index of the other combo box pair and update the bound note"""
        if type(self._combo_box_pair) is not CustomSelectionComboBox:
            raise AssertionError("Combo box pair has not been set.")

        # invert the index of the pair
        if self._combo_box_pair.currentIndex() == 0:
            self._combo_box_pair.setCurrentIndex(1)
        else:
            self._combo_box_pair.setCurrentIndex(0)

        # swap the bound notes between the combo boxes
        temp_note = self._bound_note
        self.set_bound_note(self._combo_box_pair.get_bound_note())
        self._combo_box_pair.set_bound_note(temp_note)

    def set_combo_box_pair(self, combo_box: "CustomSelectionComboBox"):
        self._combo_box_pair: "CustomSelectionComboBox" = combo_box

    def set_bound_note(self, note: Note):
        self._bound_note = note

    def set_source(self, var: bool):
        self._is_source = var

    def get_combo_box_pair(self) -> "CustomSelectionComboBox":
        if type(self._combo_box_pair) is not CustomSelectionComboBox:
            raise AssertionError("Combo box pair has not been set.")
        return self._combo_box_pair

    def get_bound_note(self) -> Note:
        if self._bound_note is None:
            raise AssertionError("No bound note set.")
        return self._bound_note

    def is_source(self):
        return self._is_source
