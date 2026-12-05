"""
rename_tool.ui

UI implementation (maya.cmds UI) for the Rename Tool.
"""
from __future__ import annotations

from maya import cmds # pyright: ignore[reportMissingImports]
from functools import partial

from .constants import PREFIXES, EXTRA_SUFFIXES, SUFFIXES, TOOL_VERSION, TOOL_DATE, TOOL_AUTHOR
from . import core, styles
from .utils import extract_suffixes, is_valid_name, strip_prefix, build_name


class RenameToolUI:
    def __init__(self):
        self.window = 'RenameWin'
        if cmds.window(self.window, exists=True):
            cmds.deleteUI(self.window, window=True)

        self._build_ui()
        cmds.showWindow(self.window)

        cmds.scriptJob(event=["SelectionChanged", self.preview_names], parent=self.window)
        self.preview_names()

    @staticmethod
    def _tf_get(ctrl):
        return cmds.textField(ctrl, q=True, text=True)

    @staticmethod
    def _tf_set(ctrl, val):
        cmds.textField(ctrl, e=True, text=val)

    @staticmethod
    def _cb_get(ctrl):
        return bool(cmds.checkBox(ctrl, q=True, v=True))

    @staticmethod
    def _cb_set(ctrl, val):
        cmds.checkBox(ctrl, e=True, v=bool(val))

    @staticmethod
    def _rb_get(ctrl):
        return int(cmds.radioButtonGrp(ctrl, q=True, sl=True))

    @staticmethod
    def _rb_set(ctrl, val):
        cmds.radioButtonGrp(ctrl, e=True, sl=int(val))

    @staticmethod
    def _sf_set(ctrl, text):
        cmds.scrollField(ctrl, e=True, text=text)

    def _build_ui(self):
        cmds.window(self.window, title=f"Rename {TOOL_VERSION}", widthHeight=(420, 890),
                    sizeable=False, resizeToFitChildren=True)
        cmds.columnLayout(adj=True, columnOffset=('both', 12))
        cmds.separator(style='none', h=12)

        cmds.rowLayout(nc=2, adjustableColumn=1, columnWidth2=(290, 106))
        styles.tag(cmds.text(label="Rename Tool", align='left',
                             annotation=f"{TOOL_AUTHOR} | {TOOL_DATE}"), "appName")
        styles.tag(cmds.button(label="Reset values", c=self.reset_values, h=30), "danger")
        cmds.setParent('..')
        cmds.separator(style='none', h=12)

        styles.tag(cmds.text(label="NAME", align='left'), "sectionLabel")
        cmds.separator(style='none', h=4)
        cmds.rowLayout(nc=3, adj=2, cw3=(66, 260, 70), columnAttach=[(2, 'left', 8), (3, 'left', 8)])
        styles.tag(cmds.button(label='N', w=66, h=28, c=self.get_name), "secondaryAction")
        self.renameField = cmds.textField(placeholderText='name_type', h=28, cc=self.preview_names)
        styles.tag(cmds.button(label="Add", h=28, c=self.rename_objects), "accent")
        cmds.setParent('..')
        cmds.separator(style='single', h=12)

        styles.tag(cmds.text(label="PREFIX", align='left'), "sectionLabel")
        cmds.separator(style='none', h=4)
        cmds.rowLayout(nc=3, adj=2, cw3=(66, 260, 70), columnAttach=[(2, 'left', 8), (3, 'left', 8)])
        styles.tag(cmds.button(label='P', w=66, h=28, c=self.get_prefix_from_sel), "secondaryAction")
        self.prefixField = cmds.textField(placeholderText='prefix_', h=28, cc=self.preview_names)
        styles.tag(cmds.button(label="Add", h=28, c=self.add_prefix), "accent")
        cmds.setParent('..')
        cmds.separator(style='none', h=8)
        cmds.rowLayout(nc=6, cw6=[66] * 6, generalSpacing=0)
        for p in PREFIXES:
            cmds.button(label=p, w=66, h=28, c=partial(self.set_prefix, p))
        cmds.setParent('..')
        cmds.separator(style='single', h=12)

        styles.tag(cmds.text(label="SUFFIX", align='left'), "sectionLabel")
        cmds.separator(style='none', h=4)
        cmds.rowLayout(nc=3, adj=2, cw3=(66, 260, 70), columnAttach=[(2, 'left', 8), (3, 'left', 8)])
        styles.tag(cmds.button(label='S', w=66, h=28, c=self.get_suffix_from_sel), "secondaryAction")
        self.suffixField = cmds.textField(placeholderText='_suffix1', h=28, cc=self.preview_names)
        styles.tag(cmds.button(label="Add", h=28, c=self.add_suffix), "accent")
        cmds.setParent('..')
        cmds.separator(style='none', h=8)

        cmds.rowLayout(nc=2, adjustableColumn=2, columnWidth2=(130, 266))
        cmds.text(label="Quick suffix target:", align='left')
        self.quickSuffixTarget = cmds.radioButtonGrp(
            labelArray2=['Suffix', 'Second suffix'], numberOfRadioButtons=2,
            cw2=(100, 150), sl=1, cc=self.preview_names
        )
        cmds.setParent('..')
        cmds.separator(style='none', h=8)
        cmds.rowLayout(nc=6, cw6=[66] * 6, generalSpacing=0)
        for s in ['_ctrl', '_jnt', '_null', '_loc', '_geo', '_old']:
            cmds.button(label=s, w=66, h=28, c=partial(self.quick_suffix, s))
        cmds.setParent('..')
        cmds.rowLayout(nc=6, cw6=[66] * 6, generalSpacing=0)
        for s in ['_CTRL', '_JNT', '_NULL', '_LOC', '_GEO', '_OLD']:
            cmds.button(label=s, w=66, h=28, c=partial(self.quick_suffix, s))
        cmds.setParent('..')
        cmds.separator(style='none', h=4)
        styles.tag(cmds.button(label="More...", h=28, c=self.open_extra_suffix_window), "secondaryAction")
        cmds.separator(style='single', h=12)

        styles.tag(cmds.text(label="SECOND SUFFIX", align='left'), "sectionLabel")
        cmds.separator(style='none', h=4)
        cmds.rowLayout(nc=4, adj=3, cw4=(96, 40, 190, 70),
                       columnAttach=[(2, 'left', 8), (3, 'left', 8), (4, 'left', 8)])
        self.enableSecondSuffixCheckbox = cmds.checkBox(label="Enable", w=88, v=False, cc=self.toggle_second_suffix_ui)
        styles.tag(cmds.button(label='S2', h=28, c=self.get_second_suffix_from_sel), "secondaryAction")
        self.secondSuffixField = cmds.textField(enable=False, placeholderText='_suffix2', h=28, cc=self.preview_names)
        self.secondSuffixAddBtn = cmds.button(label="Add", enable=False, h=28, c=self.add_second_suffix)
        styles.tag(self.secondSuffixAddBtn, "accent")
        cmds.setParent('..')
        cmds.separator(style='single', h=12)

        self.skipNumberCheckbox = cmds.checkBox(label="Do not add a number", v=True, cc=self.preview_names)
        cmds.separator(style='none', h=4)
        self.preservePartsCheckbox = cmds.checkBox(label="Preserve existing suffix", v=False, cc=self.preview_names)
        cmds.separator(style='none', h=4)
        self.nameFirstCheckbox = cmds.checkBox(
            label="Name-first order (name_prefix_suffix1_suffix2)",
            v=False,
            cc=self.preview_names
        )
        cmds.separator(style='none', h=12)

        styles.tag(cmds.button(label="Apply prefix, name and suffix", h=30, c=self.full_rename), "confirm")
        cmds.separator(style='none', h=12)
        cmds.rowLayout(nc=2, columnWidth2=(198, 198), generalSpacing=0)
        styles.tag(cmds.button(label="Delete prefix", w=198, h=28, c=self.delete_prefix), "secondaryAction")
        styles.tag(cmds.button(label="Delete suffix", w=198, h=28, c=self.delete_suffix), "secondaryAction")
        cmds.setParent('..')
        cmds.separator(style='single', h=12)

        styles.tag(cmds.text(label="SEARCH & REPLACE", align='left'), "sectionLabel")
        cmds.separator(style='none', h=4)
        cmds.rowLayout(nc=2, cw2=(198, 198), generalSpacing=0)
        self.searchField = cmds.textField(placeholderText='Search...', w=198, h=28, cc=self.preview_names)
        self.replaceField = cmds.textField(placeholderText='Replace...', w=198, h=28, cc=self.preview_names)
        styles.tag(self.searchField, "joinedField")
        styles.tag(self.replaceField, "joinedField")
        cmds.setParent('..')
        cmds.separator(style='none', h=8)
        cmds.rowLayout(nc=3, cw3=(132, 132, 132), generalSpacing=0)
        styles.tag(cmds.button(label="Selection", w=132, h=28, c=partial(self.search_replace, 'selection')), "secondaryAction")
        styles.tag(cmds.button(label="Hierarchy", w=132, h=28, c=partial(self.search_replace, 'hierarchy')), "secondaryAction")
        styles.tag(cmds.button(label="All", w=132, h=28, c=partial(self.search_replace, 'all')), "secondaryAction")
        cmds.setParent('..')
        cmds.separator(style='single', h=12)

        styles.tag(cmds.text(label="PREVIEW", align='left'), "sectionLabel")
        cmds.separator(style='none', h=4)
        self.previewField = cmds.scrollField(editable=False, wordWrap=False, h=48)
        cmds.separator(style='none', h=8)
        styles.tag(cmds.button(label="Update preview", c=self.preview_names, h=28), "secondaryAction")
        cmds.separator(style='none', h=16)
        styles.apply(self.window)

    def open_extra_suffix_window(self, *_):
        win_name = "ExtraSuffixWin"
        if cmds.window(win_name, exists=True):
            cmds.deleteUI(win_name, window=True)

        if cmds.windowPref(win_name, exists=True):
            cmds.windowPref(win_name, edit=True, widthHeight=(304, 140))
        cmds.window(win_name, title="Extra suffixes", widthHeight=(304, 140),
                    sizeable=False, resizeToFitChildren=True)
        cmds.columnLayout(adj=True, columnOffset=('both', 12), rs=0)
        cmds.separator(style='none', h=8)

        row = []
        for i, suf in enumerate(EXTRA_SUFFIXES, 1):
            row.append(suf)
            if i % 4 == 0 or i == len(EXTRA_SUFFIXES):
                cmds.rowLayout(nc=len(row), columnWidth=[(j, 70) for j in range(1, len(row) + 1)],
                               generalSpacing=0)
                for s in row:
                    cmds.button(label=s, w=70, h=28, c=partial(self.quick_suffix, s))
                cmds.setParent('..')
                row = []
        cmds.separator(style='none', h=12)
        styles.apply(win_name)
        cmds.showWindow(win_name)

    def rename_objects(self, *_):
        name_base = self._tf_get(self.renameField)
        sel = core.selected_transforms()
        if not sel:
            cmds.warning("Select objects to rename")
            return
        if not name_base:
            cmds.warning("Enter a name to rename")
            return

        skip = self._cb_get(self.skipNumberCheckbox)
        name_first = self._cb_get(self.nameFirstCheckbox)

        for i, obj in enumerate(sel):
            index = None if (skip and len(sel) == 1) else i + 1
            core.rename_with_preserved_parts(obj, name_base, index, name_first)

        self.preview_names()

    def add_prefix(self, *_):
        prefix_val = self._tf_get(self.prefixField) or ""
        sel = core.selected_transforms()
        if not sel:
            cmds.warning("Select objects to rename")
            return
        if not prefix_val:
            cmds.warning("Type a prefix to rename")
            return

        name_first = self._cb_get(self.nameFirstCheckbox)
        core.add_prefix_to_objects(sel, prefix_val, name_first)
        self.preview_names()

    def add_suffix(self, *_):
        sel = core.selected_transforms()
        if not sel:
            cmds.warning("Select objects to add a suffix")
            return

        suffix_val = self._tf_get(self.suffixField) or ""
        if suffix_val and not suffix_val.startswith('_'):
            suffix_val = '_' + suffix_val
            self._tf_set(self.suffixField, suffix_val)

        preserve = self._cb_get(self.preservePartsCheckbox)
        core.add_suffix_to_objects(sel, suffix_val, preserve)
        self.preview_names()

    def add_second_suffix(self, *_):
        sel = core.selected_transforms()
        if not sel:
            cmds.warning("Select objects to add a second suffix")
            return

        preserve = self._cb_get(self.preservePartsCheckbox)
        suffix2_val = self._tf_get(self.secondSuffixField) or ""
        if suffix2_val and not suffix2_val.startswith('_'):
            suffix2_val = '_' + suffix2_val
            self._tf_set(self.secondSuffixField, suffix2_val)

        core.add_second_suffix_to_objects(sel, suffix2_val, preserve)
        self.preview_names()

    def delete_prefix(self, *_):
        core.delete_prefix(core.selected_transforms())
        self.preview_names()

    def delete_suffix(self, *_):
        core.delete_suffix(core.selected_transforms(), SUFFIXES)
        self.preview_names()

    def search_replace(self, scope, *_):
        core.search_replace(scope, self._tf_get(self.searchField), self._tf_get(self.replaceField))
        self.preview_names()

    def quick_suffix(self, suffix, *_):
        if not suffix.startswith('_'):
            suffix = '_' + suffix
        if self._rb_get(self.quickSuffixTarget) == 2:
            self._tf_set(self.secondSuffixField, suffix)
        else:
            self._tf_set(self.suffixField, suffix)
        self.preview_names()

    def toggle_second_suffix_ui(self, *_):
        state = self._cb_get(self.enableSecondSuffixCheckbox)
        cmds.textField(self.secondSuffixField, e=True, en=state)
        cmds.button(self.secondSuffixAddBtn, e=True, en=state)
        self.preview_names()

    def full_rename(self, *_):
        sel = core.selected_transforms()
        if not sel:
            cmds.warning("Select objects to rename")
            return

        base = self._tf_get(self.renameField)
        if not base:
            cmds.warning("Enter a base name to reenumerate")
            return

        raw_prefix = self._tf_get(self.prefixField) or ""
        raw_suffix = self._tf_get(self.suffixField) or ""
        raw_suffix2 = self._tf_get(self.secondSuffixField) or ""

        name_first = self._cb_get(self.nameFirstCheckbox)
        preserve = self._cb_get(self.preservePartsCheckbox)
        skip = self._cb_get(self.skipNumberCheckbox)

        for i, obj in enumerate(sel):
            old = obj.split("|")[-1]
            index = None if (skip and len(sel) == 1) else i + 1

            sv = "" if preserve else raw_suffix
            sv2 = "" if preserve else raw_suffix2

            new_name = build_name(
                base=base,
                index=index,
                prefix=raw_prefix,
                suffix=sv,
                suffix2=sv2,
                name_first=name_first
            )

            if preserve:
                _, found = extract_suffixes(old, 2)
                if not sv and len(found) > 0 and not new_name.endswith(found[0]):
                    new_name = new_name + found[0]
                if not sv2 and len(found) > 1 and not new_name.endswith(found[1]):
                    new_name = new_name + found[1]

            if not is_valid_name(new_name):
                cmds.warning(f"'{new_name}' contains forbidden characters")
                continue

            try:
                cmds.rename(obj, new_name)
            except RuntimeError as err:
                cmds.warning(f"Could not rename '{old}': {err}")

        self.preview_names()

    def get_name(self, *_):
        sel = core.selected_transforms()
        if not sel:
            return
        name = sel[0].split("|")[-1]
        name_first = self._cb_get(self.nameFirstCheckbox)
        no_pref = strip_prefix(name, name_first)
        core_name, _ = extract_suffixes(no_pref, 2)
        self._tf_set(self.renameField, core_name)
        self.preview_names()

    def get_prefix_from_sel(self, *_):
        sel = core.selected_transforms()
        if not sel:
            return
        name = sel[0].split("|")[-1]
        name_first = self._cb_get(self.nameFirstCheckbox)
        core_rest, _ = extract_suffixes(name, 2)

        prefix = ""
        if name_first:
            for p in PREFIXES:
                inv = '_' + p.strip('_')
                if core_rest.endswith(inv):
                    prefix = inv
                    break
        else:
            for p in PREFIXES:
                if name.startswith(p):
                    prefix = p
                    break

        self._tf_set(self.prefixField, prefix)
        self.preview_names()

    def get_suffix_from_sel(self, *_):
        sel = core.selected_transforms()
        if not sel:
            return
        name = sel[0].split("|")[-1]
        name_first = self._cb_get(self.nameFirstCheckbox)
        _, suffixes = extract_suffixes(strip_prefix(name, name_first), 2)
        sfx1 = suffixes[0] if len(suffixes) > 0 else ""
        self._tf_set(self.suffixField, sfx1)
        self.preview_names()

    def get_second_suffix_from_sel(self, *_):
        sel = core.selected_transforms()
        if not sel:
            return
        name = sel[0].split("|")[-1]
        name_first = self._cb_get(self.nameFirstCheckbox)
        _, suffixes = extract_suffixes(strip_prefix(name, name_first), 2)
        sfx2 = suffixes[1] if len(suffixes) > 1 else ""
        self._tf_set(self.secondSuffixField, sfx2)
        self.preview_names()

    def set_prefix(self, prefix, *_):
        core_p = prefix.strip('_')
        new_pref = f"_{core_p}" if self._cb_get(self.nameFirstCheckbox) else f"{core_p}_"
        self._tf_set(self.prefixField, new_pref)
        self.preview_names()

    def preview_names(self, *_):
        base = self._tf_get(self.renameField)
        prefix_val = self._tf_get(self.prefixField) or ""
        suffix_val = self._tf_get(self.suffixField) or ""
        suffix2_val = ""

        name_first = self._cb_get(self.nameFirstCheckbox)
        skip = self._cb_get(self.skipNumberCheckbox)
        preserve = self._cb_get(self.preservePartsCheckbox)

        if suffix_val and not suffix_val.startswith('_'):
            suffix_val = '_' + suffix_val

        if self._cb_get(self.enableSecondSuffixCheckbox):
            suffix2_val = self._tf_get(self.secondSuffixField) or ""
            if suffix2_val and not suffix2_val.startswith('_'):
                suffix2_val = '_' + suffix2_val

        search_txt = self._tf_get(self.searchField)
        replace_txt = self._tf_get(self.replaceField)

        sel = core.selected_transforms()
        if sel:
            old_name = sel[0].split("|")[-1]
            index = None if (skip and len(sel) == 1) else 1
            core_guess = base or old_name

            suffix = "" if preserve else suffix_val
            suffix2 = "" if preserve else suffix2_val

            new_name = build_name(
                base=core_guess,
                index=index,
                prefix=prefix_val,
                suffix=suffix,
                suffix2=suffix2,
                name_first=name_first
            )
            if search_txt:
                new_name = new_name.replace(search_txt, replace_txt)

            if new_name == old_name:
                self._sf_set(self.previewField, f"{old_name} selected")
                styles.tag(self.previewField, "previewSelected")
            elif not is_valid_name(new_name):
                self._sf_set(self.previewField, "Contains forbidden characters")
                styles.tag(self.previewField, "previewError")
            else:
                self._sf_set(self.previewField, f"{old_name} -> {new_name}")
                styles.tag(self.previewField, "previewSuccess")
        else:
            if not base and not prefix_val and not suffix_val and not suffix2_val:
                self._sf_set(self.previewField, "")
                styles.tag(self.previewField, "")
                return
            index = None if skip else 1
            suffix = "" if preserve else suffix_val
            suffix2 = "" if preserve else suffix2_val
            new_name = build_name(
                base=base,
                index=index,
                prefix=prefix_val,
                suffix=suffix,
                suffix2=suffix2,
                name_first=name_first
            )
            self._sf_set(self.previewField, new_name)
            styles.tag(self.previewField, "previewSuccess")

    def clear_preview(self):
        self._sf_set(self.previewField, "")
        styles.tag(self.previewField, "")

    def reset_values(self, *_):
        self._tf_set(self.renameField, "")
        self._tf_set(self.prefixField, "")
        self._tf_set(self.suffixField, "")
        self._tf_set(self.secondSuffixField, "")
        self._tf_set(self.searchField, "")
        self._tf_set(self.replaceField, "")

        self._cb_set(self.enableSecondSuffixCheckbox, False)
        self.toggle_second_suffix_ui()

        self._rb_set(self.quickSuffixTarget, 1)

        self._cb_set(self.skipNumberCheckbox, True)
        self._cb_set(self.preservePartsCheckbox, False)
        self._cb_set(self.nameFirstCheckbox, False)

        self.clear_preview()
        self.preview_names()
