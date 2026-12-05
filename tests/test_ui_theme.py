import importlib
import sys
import types
import unittest
from unittest import mock


class ThemeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        maya = types.ModuleType("maya")
        maya.cmds = mock.MagicMock()
        maya.OpenMayaUI = types.SimpleNamespace(MQtUtil=mock.MagicMock())
        qt = types.ModuleType("PySide6")
        qt.QtWidgets = types.SimpleNamespace(QWidget=object)
        shiboken = types.ModuleType("shiboken6")
        shiboken.wrapInstance = mock.MagicMock()
        cls.modules = mock.patch.dict(sys.modules, {
            "maya": maya, "maya.cmds": maya.cmds, "PySide6": qt, "shiboken6": shiboken,
        })
        cls.modules.start()
        cls.ui = importlib.import_module("rename_tool.ui")
        cls.styles = importlib.import_module("rename_tool.styles")
        cls.maya = maya
        cls.shiboken = shiboken

    @classmethod
    def tearDownClass(cls):
        cls.modules.stop()

    def test_styles_apply_to_window_and_report_missing_control(self):
        widget = mock.MagicMock()
        self.maya.OpenMayaUI.MQtUtil.findWindow.return_value = 123
        self.shiboken.wrapInstance.return_value = widget
        self.styles.apply("RenameWin")
        widget.setStyleSheet.assert_called_once_with(self.styles.STYLE)

        self.maya.OpenMayaUI.MQtUtil.findControl.return_value = None
        with self.assertRaisesRegex(RuntimeError, "missing"):
            self.styles.tag("missing", "confirm")

    def test_both_windows_apply_theme_and_use_action_roles(self):
        ui = self.ui.RenameToolUI.__new__(self.ui.RenameToolUI)
        ui.window = "RenameWin"
        cmds = mock.MagicMock()
        with mock.patch.object(self.ui, "cmds", cmds), mock.patch.object(self.ui, "styles") as styles:
            ui._build_ui()
            main_window = next(call for call in cmds.window.call_args_list
                               if call.args == ("RenameWin",) and not call.kwargs.get("exists"))
            self.assertTrue(main_window.kwargs["resizeToFitChildren"])
            self.assertEqual(main_window.kwargs["title"], f"Rename {self.ui.TOOL_VERSION}")
            header = next(call for call in cmds.text.call_args_list if call.kwargs.get("label") == "Rename Tool")
            self.assertIn(self.ui.TOOL_AUTHOR, header.kwargs["annotation"])
            roles = [call.args[1] for call in styles.tag.call_args_list]
            self.assertEqual(roles.count("confirm"), 1)
            self.assertEqual(roles.count("danger"), 1)
            styles.apply.assert_called_once_with("RenameWin")
            self.assertTrue(all("bgc" not in call.kwargs for call in cmds.button.call_args_list))

            ui.open_extra_suffix_window()
            styles.apply.assert_called_with("ExtraSuffixWin")
            extra_window = next(call for call in cmds.window.call_args_list
                                if call.args == ("ExtraSuffixWin",) and not call.kwargs.get("exists"))
            self.assertFalse(extra_window.kwargs["sizeable"])
            self.assertTrue(extra_window.kwargs["resizeToFitChildren"])

    def test_preview_state_does_not_replace_text_with_bright_background(self):
        ui = self.ui.RenameToolUI.__new__(self.ui.RenameToolUI)
        for field in ("renameField", "prefixField", "suffixField", "secondSuffixField",
                      "searchField", "replaceField", "previewField", "nameFirstCheckbox",
                      "skipNumberCheckbox", "preservePartsCheckbox", "enableSecondSuffixCheckbox"):
            setattr(ui, field, field)
        values = {field: "" for field in ("renameField", "prefixField", "suffixField",
                                          "secondSuffixField", "searchField", "replaceField")}
        with mock.patch.object(ui, "_tf_get", side_effect=lambda field: values[field]), \
                mock.patch.object(ui, "_cb_get", side_effect=lambda field: field == "skipNumberCheckbox"), \
                mock.patch.object(ui, "_sf_set") as set_text, \
                mock.patch.object(self.ui.core, "selected_transforms", return_value=["old"]), \
                mock.patch.object(self.ui.styles, "tag") as tag:
            ui.preview_names()
            set_text.assert_called_with("previewField", "old selected")
            tag.assert_called_with("previewField", "previewSelected")
            values["renameField"] = "bad name"
            ui.preview_names()
            set_text.assert_called_with("previewField", "Contains forbidden characters")
            tag.assert_called_with("previewField", "previewError")
            values["renameField"] = "new"
            ui.preview_names()
            set_text.assert_called_with("previewField", "old -> new")
            tag.assert_called_with("previewField", "previewSuccess")

    def test_extra_suffix_window_updates_only_existing_size_preference(self):
        ui = self.ui.RenameToolUI.__new__(self.ui.RenameToolUI)
        cmds = mock.MagicMock()
        with mock.patch.object(self.ui, "cmds", cmds), mock.patch.object(self.ui, "styles"):
            cmds.windowPref.return_value = True
            ui.open_extra_suffix_window()
            cmds.windowPref.assert_any_call("ExtraSuffixWin", edit=True, widthHeight=(304, 140))
            cmds.windowPref.reset_mock()
            cmds.windowPref.return_value = False
            ui.open_extra_suffix_window()
            cmds.windowPref.assert_called_once_with("ExtraSuffixWin", exists=True)

    def test_grouped_buttons_and_second_suffix_checkbox(self):
        ui = self.ui.RenameToolUI.__new__(self.ui.RenameToolUI)
        ui.window = "RenameWin"
        cmds = mock.MagicMock()
        with mock.patch.object(self.ui, "cmds", cmds), mock.patch.object(self.ui, "styles") as styles:
            ui._build_ui()
            checkbox = cmds.checkBox.call_args_list[0]
            self.assertEqual(checkbox.kwargs["label"], "Enable")
            self.assertEqual(checkbox.kwargs["cc"], ui.toggle_second_suffix_ui)
            self.assertGreaterEqual(
                sum(call.kwargs.get("style") == "single" for call in cmds.separator.call_args_list), 6
            )
            for label, width in [("N", 66), ("P", 66), ("S", 66), ("l_", 66), ("_ctrl", 66), ("_CTRL", 66),
                                 ("Delete prefix", 198), ("Selection", 132)]:
                button = next(call for call in cmds.button.call_args_list if call.kwargs.get("label") == label)
                self.assertEqual(button.kwargs["w"], width)

            for placeholder in ("Search...", "Replace..."):
                field = next(call for call in cmds.textField.call_args_list
                             if call.kwargs.get("placeholderText") == placeholder)
                self.assertEqual(field.kwargs["w"], 198)
            self.assertEqual(sum(call.args[1] == "joinedField" for call in styles.tag.call_args_list), 2)
            cmds.checkBox.return_value = True
            with mock.patch.object(ui, "preview_names"):
                ui.toggle_second_suffix_ui()
            cmds.textField.assert_called_with(ui.secondSuffixField, e=True, en=True)
            cmds.button.assert_called_with(ui.secondSuffixAddBtn, e=True, en=True)

    def test_only_requested_buttons_receive_lighter_style(self):
        ui = self.ui.RenameToolUI.__new__(self.ui.RenameToolUI)
        ui.window = "RenameWin"
        cmds = mock.MagicMock()
        buttons = []

        def create_button(**kwargs):
            control = "button{}".format(len(buttons))
            buttons.append((control, kwargs["label"]))
            return control

        cmds.button.side_effect = create_button
        with mock.patch.object(self.ui, "cmds", cmds), mock.patch.object(self.ui, "styles") as styles:
            ui._build_ui()
            tagged = {call.args[0] for call in styles.tag.call_args_list if call.args[1] == "secondaryAction"}
            expected_labels = {"N", "P", "S", "S2", "More...", "Delete prefix", "Delete suffix",
                               "Selection", "Hierarchy", "All", "Update preview"}
            self.assertEqual(tagged, {control for control, label in buttons if label in expected_labels})
            accented = {call.args[0] for call in styles.tag.call_args_list if call.args[1] == "accent"}
            self.assertEqual(accented, {control for control, label in buttons if label == "Add"})
            self.assertNotIn(next(control for control, label in buttons if label == "_ctrl"), tagged)


if __name__ == "__main__":
    unittest.main()
