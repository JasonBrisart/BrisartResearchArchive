"""
File: tests/test_gui.py

Purpose
-------
Verify the desktop window's behavior without a display: every control exists, Build runs on
  the worker and shows the right dialogs, Recent Exports refreshes (proving the GUI records
  history), Performance lives on the Extras tab and Recent Exports on the Exports tab, the View tab hides and
  restores sections in place and remembers the choice without changing any setting, the
  layout reflows and a scrollbar exists only while a tab's content is taller than its
  window, the mouse wheel scrolls the tab under the pointer wherever the pointer is in it
  (and leaves a text box that can scroll itself alone), the Expert Mode button shows and hides the Advanced Filters (off by default,
  remembered, saved in profiles, and the only switch for them), the note beside it says when
  custom filters are hidden, Reset to Default Settings restores only the Advanced Filters to
  the selected profile's defaults after asking, the Extras tab disappears (now and at the next launch) when every one of its
  sections is hidden, hiding a section gives its space back on every tab (in real Tk a frame
  whose last child is removed keeps its old height, and the stand-in's layout model copies that
  rule, so these tests measure the holder frames instead of recomputing heights), the About tab
  has no update controls, hidden settings survive builds and profile
  saves, profiles round-trip, closing
  mid-build cancels and cleans up, profile save failures show an error instead of crashing,
  and the CPU Cores selector on simulated 1-, 4-, and 64-core machines. Also verifies that every
  export setting has a control (the Advanced Filters text boxes edit, validate, survive hiding,
  and are remembered), that size fields round-trip every byte count, and that a custom profile
  saves and restores everything: all settings, Open Export Folder After Build, the View choices,
  Expert Mode, and (optionally) the project folder, skipping a missing folder with a note and leaving the
  window alone for a profile saved without a window half. Also verifies
  JobRunner results, errors, and refusing overlapping jobs.
  Since v4.7.0 it also verifies that every long text wraps to the width it is given and is placed
  to stretch (fixed wraplengths cut text off in a narrow window); that Recent Exports is its own
  Exports tab, hidden with its section and still hidden by the key v4.6.0 saved; that the Git
  History Limit sits under Include Git State on the Extras tab and is not an Advanced Filter; that
  the output sections are nested in the Overview, Listings, File Contents, and Export Files groups and
  reach the settings, with the archive depth beside Scan Inside Archives and disabled while it is off;
  that only folders are ever opened; that saving, loading, and deleting a custom profile say so in the
  status bar; and that 120 random settings survive the window's controls and a saved profile
  unchanged in both directions.
  Since v4.8.0 it also verifies that Max Characters per Context File and the completeness switch sit
  in Export Settings, visible without Expert Mode (the switch is no longer an Advanced Filter, and a
  value below 10,000 stops the build before it starts); that More Output Sections appears only in
  Expert Mode, reaches the settings, and is announced when hidden switches are off; and that the
  Exports tab filters, sizes, describes a folder's parts and ZIP, copies a path, reuses a project
  folder, opens only the export's own context file, opens the folder on double-click, removes one
  entry without deleting its folder, and treats its placeholder rows as no selection; that the
  Memory Limit is typed in Export Settings in % (1 to 100) or MB (at least 64), converts when the
  unit is switched, refuses anything else, keeps the loaded percent with an MB limit, and survives a
  saved profile; that the nested-archive depth is typed (1 to 99) with an Unlimited checkbox that
  disables it; that the Activity Log shows the newest line first;
  and that Automatic Exports refuses a bad interval or an empty folder, saves a valid plan, runs an
  export when due without any dialog, does not run again before the interval, runs at once on Run
  Automatic Export Now, and shows both exports in the Activity Log. The random settings also cover
  the memory limit.

Communication / relationships
-----------------------------
Imports tests/support.py (APP_ROOT). Each GUI scenario runs in a fresh Python process with
  tests/fake_tk.py installed as tkinter, then imports the real gui/ modules and builds each
  tab into its own frame, so inside(widget, frame) can tell which tab owns a control. JobRunner tests
  import gui/jobs.py directly.

Settings / parameters
---------------------
Scenarios time out after 120 s. cores replaces gui.state.detect_cpu_cores inside the
  scenario process.

Edge cases
----------
Running each scenario in its own process keeps the fake tkinter out of every other test.

Known limitations
-----------------
Checks wiring and behavior, not appearance: layout, colors, fonts, and real Tk threading
  need a manual look on a real display.

Examples
--------
From the directory containing run.py:

    python -m unittest discover -s tests -p test_gui.py -v
"""

import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from threading import Event

from support import APP_ROOT

from gui.jobs import JobRunner

PRELUDE = textwrap.dedent('''
    import sys, time
    sys.path.insert(0, {root!r})
    sys.path.insert(0, {tests!r})
    import fake_tk
    fake_tk.install()
    from pathlib import Path
    from application import storage
    import tkinter as tk
    import gui.state
    {cores_patch}
    from gui.state import make_gui_state, build_settings_from_state
    from gui.build_tab import create_build_tab
    from gui.options_tab import create_options_tab
    from gui.extras_tab import create_extras_tab
    from gui.exports_tab import create_exports_tab
    from gui.view_tab import create_view_tab
    from gui.about_tab import create_about_tab
    window = tk.Tk()
    state = make_gui_state()
    build_frame, exports_frame, options_frame, extras_frame, view_frame, about_frame = (tk.Frame(window) for _ in range(6))
    create_build_tab(parent=build_frame, window=window, state=state)
    create_options_tab(parent=options_frame, state=state)
    create_exports_tab(parent=exports_frame, state=state)
    create_extras_tab(parent=extras_frame, state=state)
    create_view_tab(parent=view_frame, state=state)
    create_about_tab(parent=about_frame)
    def inside(widget, frame):
        while widget is not None:
            if widget is frame:
                return True
            widget = widget.master
        return False
    def labelled(kind, text):
        return [w for w in fake_tk.REGISTRY if w.kind == kind and w.options.get('text') == text]
    build_button = fake_tk.buttons('Build Project Context')[0]
''')


class GuiTests(unittest.TestCase):
    def run_scenario(self, body, files=None, cores=None):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            project = base / "project"
            project.mkdir()
            for name, text in (files or {"sample.py": "print(1)\n"}).items():
                path = project / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            cores_patch = f"gui.state.detect_cpu_cores = lambda: {cores}" if cores else ""
            code = PRELUDE.format(root=str(APP_ROOT), tests=str(APP_ROOT / "tests"), cores_patch=cores_patch)
            code += f"project = Path({str(project)!r})\n" + textwrap.dedent(body)
            env = dict(os.environ, PCH_STATE_DIR=str(base / "state"))
            result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=120, env=env)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_v3_controls_build_on_worker_and_refresh_history(self):
        self.run_scenario('''
            labels = {w.options.get('text') for w in fake_tk.REGISTRY}
            for text in ('Browse', 'Open Last Export Folder', 'Open Selected Export Folder',
                         'Refresh', 'Clear History', 'Save Current As', 'Load Selected', 'Delete Selected', 'Refresh List'):
                assert text in labels, text
            assert 'Open Releases Page' not in labels and 'Updates' not in labels
            about = [w.options.get('text') or '' for w in fake_tk.REGISTRY if w.kind == 'Label']
            assert any('Author: Jason Brisart' + chr(10) + 'Brisart Research Archive' in t for t in about), about
            assert not any('github' in t.lower() for t in about)
            state.selected_folder.set(str(project))
            build_button.invoke()
            assert build_button.options.get('state') == 'disabled'
            window.run_pending()
            assert build_button.options.get('state') == 'normal'
            assert 'Build Complete' in [m[1] for m in fake_tk.MESSAGES], fake_tk.MESSAGES
            done = [m for m in fake_tk.MESSAGES if m[1] == 'Build Complete'][-1]
            assert 'Memory: peak ' in done[2] and '(60% of ' in done[2], done
            assert state.last_export_dir is not None and state.last_export_dir.is_dir()
            tree = [w for w in fake_tk.REGISTRY if w.kind == 'Treeview'][0]
            rows = [tree.items[i] for i in tree.get_children()]
            assert len(rows) == 1 and rows[0][2] == 1, rows
            assert state.status_text.get() == 'Done. Included 1 files.'
        ''')

    def test_completeness_failure_shows_build_stopped(self):
        self.run_scenario('''
            state.selected_folder.set(str(project))
            state.max_file_mb_var.set('0.000001')
            build_button.invoke()
            window.run_pending()
            assert ('showwarning', 'Build Stopped') in [(m[0], m[1]) for m in fake_tk.MESSAGES], fake_tk.MESSAGES
            assert state.status_text.get() == 'Build stopped.'
        ''')

    def test_missing_folder_is_rejected_before_worker(self):
        self.run_scenario('''
            build_button.invoke()
            assert state.jobs.thread is None
            assert fake_tk.MESSAGES[-1][1] == 'Build Stopped'
        ''')

    def test_every_setting_comes_from_a_control_and_presets_restore_defaults(self):
        self.run_scenario('''
            from export.settings import settings_for_profile
            state.extensions_var.set('py, custom')
            state.exclude_dirs_var.set('tmp, scratch')
            state.exclude_files_var.set('notes.txt')
            state.exclude_suffixes_var.set('.png')
            state.require_complete_var.set(False)
            state.git_limit_var.set('9')
            state.workers_var.set('2 cores')
            settings = build_settings_from_state(state)
            assert settings.include_extensions == {'.py', '.custom'}, settings.include_extensions
            assert settings.exclude_dirs == {'tmp', 'scratch'} and settings.exclude_files == {'notes.txt'}
            assert settings.exclude_suffixes == {'.png'} and settings.require_complete_source is False
            assert settings.git_state_commit_limit == 9 and settings.workers == 2
            state.profile_var.set('standard')
            settings = build_settings_from_state(state)
            expected = settings_for_profile('standard')
            assert settings.include_extensions == expected.include_extensions
            assert settings.exclude_dirs == expected.exclude_dirs and '.env' in settings.exclude_files
            assert settings.exclude_suffixes == expected.exclude_suffixes
            assert settings.profile == 'standard' and settings.workers == 'auto', settings.workers
            assert settings == build_settings_from_state(state) and settings.git_state_commit_limit == 5
        ''', cores=4)

    def test_size_fields_round_trip_every_byte_count(self):
        self.run_scenario('''
            from gui.state import bytes_to_mb_text, parse_mb_to_bytes
            for n in list(range(1, 5000)) + [123456789, 2_000_000, 10 ** 10, 489, 251, 99_999_999_999]:
                assert parse_mb_to_bytes(bytes_to_mb_text(n), 'x') == n, n
            from application import storage
            from export.settings import settings_for_profile
            saved = settings_for_profile('archive')
            saved.max_file_bytes, saved.max_total_bytes = 489, 251_001
            storage.save_profile('Odd', saved)
            state.custom_profile_var.set('Odd')
            fake_tk.buttons('Load Selected')[0].invoke()
            assert build_settings_from_state(state).max_file_bytes == 489
            assert build_settings_from_state(state).max_total_bytes == 251_001
        ''')

    def test_advanced_filters_edit_validate_and_survive_hiding(self):
        self.run_scenario('''
            boxes = [w for w in fake_tk.REGISTRY if w.kind == 'Text' and inside(w, options_frame)]
            assert len(boxes) == 4, len(boxes)
            assert '.py' in boxes[0].content and '.env' in boxes[2].content and '.png' in boxes[3].content
            boxes[0].user_edit('py, MD\\ngo')
            assert build_settings_from_state(state).include_extensions == {'.py', '.md', '.go'}
            state.exclude_dirs_var.set('keep_out')
            assert boxes[1].content == 'keep_out', boxes[1].content
            section = labelled('LabelFrame', 'Advanced Filters')[0].master
            assert section.visible is False, 'the Advanced Filters are hidden until Expert Mode is on'
            state.expert_mode_var.set(True)
            assert section.visible is True
            state.expert_mode_var.set(False)
            assert section.visible is False
            assert build_settings_from_state(state).exclude_dirs == {'keep_out'}
            state.expert_mode_var.set(True)
            assert section.visible is True
            for text, expected in ((' , ', 'cannot be empty'),):
                boxes[0].user_edit(text)
                try:
                    build_settings_from_state(state)
                except ValueError as exc:
                    assert expected in str(exc), exc
                else:
                    raise AssertionError('an empty extension list must be rejected')
            boxes[0].user_edit('py')
            state.custom_profile_var.set('Bad')
            for variable, text in ((state.exclude_dirs_var, 'a/b'), (state.exclude_files_var, 'c\\\\d'), (state.git_limit_var, 'many')):
                before = variable.get()
                variable.set(text)
                fake_tk.buttons('Save Current As')[0].invoke()
                assert fake_tk.MESSAGES[-1][:2] == ('showwarning', 'Invalid Settings'), fake_tk.MESSAGES[-1]
                variable.set(before)
            assert storage.list_profiles() == []
        ''')

    def test_last_used_settings_remember_the_advanced_filters(self):
        self.run_scenario('''
            state.selected_folder.set(str(project))
            state.extensions_var.set('py, custom')
            state.exclude_dirs_var.set('scratch')
            state.require_complete_var.set(False)
            build_button.invoke()
            window.run_pending()
            assert 'Build Complete' in [m[1] for m in fake_tk.MESSAGES], fake_tk.MESSAGES
            fresh = make_gui_state()
            restored = build_settings_from_state(fresh)
            assert restored.include_extensions == {'.py', '.custom'} and restored.exclude_dirs == {'scratch'}
            assert restored.require_complete_source is False
        ''')

    def test_expert_mode_button_shows_the_advanced_filters_and_is_remembered(self):
        self.run_scenario('''
            from gui.state import current_preferences
            section = labelled('LabelFrame', 'Advanced Filters')[0].master
            button = fake_tk.buttons('Expert Mode: Off')[0]
            assert inside(button, options_frame) and not inside(button, extras_frame)
            assert state.expert_mode_var.get() is False and section.visible is False
            assert not fake_tk.buttons('Expert Mode: On')
            button.invoke()
            assert state.expert_mode_var.get() is True and section.visible is True
            assert button.options['text'] == 'Expert Mode: On'
            assert storage.load_preferences().expert_mode is True
            assert make_gui_state().expert_mode_var.get() is True, 'a new window remembers Expert Mode'
            button.invoke()
            assert state.expert_mode_var.get() is False and section.visible is False
            assert button.options['text'] == 'Expert Mode: Off'
            assert storage.load_preferences().expert_mode is False
            storage.save_preferences(storage.AppPreferences(hidden_sections=('options_advanced', 'extras_git')))
            fresh = make_gui_state()
            assert 'options_advanced' not in fresh.section_vars and fresh.section_vars['extras_git'].get() is False
            assert current_preferences(fresh).hidden_sections == ('extras_git',) and fresh.expert_mode_var.get() is False
            view_labels = [w.options.get('text') for w in fake_tk.REGISTRY if w.kind == 'Checkbutton' and inside(w, view_frame)]
            assert 'Advanced filters' not in view_labels, 'Expert Mode is the only switch for the Advanced Filters'
        ''')

    def test_expert_note_says_when_custom_filters_are_hidden(self):
        self.run_scenario('''
            from export.settings import settings_for_profile
            from gui.options_tab import EXPERT_CUSTOM_NOTE, EXPERT_OFF_NOTE, EXPERT_ON_NOTE
            from gui.state import names_to_text
            assert labelled('Label', EXPERT_OFF_NOTE)
            state.exclude_files_var.set('')
            assert labelled('Label', EXPERT_CUSTOM_NOTE) and not labelled('Label', EXPERT_OFF_NOTE)
            state.expert_mode_var.set(True)
            assert labelled('Label', EXPERT_ON_NOTE) and not labelled('Label', EXPERT_CUSTOM_NOTE)
            state.expert_mode_var.set(False)
            assert labelled('Label', EXPERT_CUSTOM_NOTE)
            state.profile_var.set('standard')
            assert labelled('Label', EXPERT_OFF_NOTE), 'picking a profile restores its defaults'
            state.extensions_var.set(names_to_text(settings_for_profile('archive').include_extensions))
            assert labelled('Label', EXPERT_CUSTOM_NOTE), 'the defaults are the selected profile defaults, not archive defaults'
            state.profile_var.set('archive')
            state.exclude_dirs_var.set('a/b')
            assert labelled('Label', EXPERT_CUSTOM_NOTE), 'text that is not valid filters is not the default'
            state.exclude_dirs_var.set('')
            state.git_limit_var.set('many')
            assert labelled('Label', EXPERT_CUSTOM_NOTE)
        ''')

    def test_reset_to_default_settings_restores_only_the_advanced_filters(self):
        self.run_scenario('''
            from export.settings import settings_for_profile
            from gui.state import advanced_filters_differ, names_to_text
            reset = fake_tk.buttons('Reset to Default Settings')[0]
            assert inside(reset, options_frame) and not inside(reset, extras_frame)
            before = len(fake_tk.MESSAGES)
            reset.invoke()
            assert fake_tk.MESSAGES[-1][:2] == ('showinfo', 'Already Default') and len(fake_tk.MESSAGES) == before + 1
            state.extensions_var.set('txt')
            state.exclude_dirs_var.set('a/b')
            state.exclude_files_var.set('')
            state.exclude_suffixes_var.set('.png')
            state.require_complete_var.set(False)
            state.git_limit_var.set('9')
            state.max_file_mb_var.set('0.5')
            state.include_zip_var.set(False)
            state.workers_var.set('2 cores')
            state.include_git_state_var.set(True)
            state.output_dir_var.set('elsewhere')
            assert advanced_filters_differ(state)
            fake_tk.ASK_ANSWER[0] = False
            reset.invoke()
            assert fake_tk.MESSAGES[-1][:2] == ('askyesno', 'Reset to Default Settings'), fake_tk.MESSAGES[-1]
            assert state.extensions_var.get() == 'txt' and state.exclude_dirs_var.get() == 'a/b', 'declining changes nothing'
            fake_tk.ASK_ANSWER[0] = True
            reset.invoke()
            wanted = settings_for_profile('archive')
            settings = build_settings_from_state(state)
            assert (settings.include_extensions, settings.exclude_dirs, settings.exclude_files, settings.exclude_suffixes) == (
                wanted.include_extensions, wanted.exclude_dirs, wanted.exclude_files, wanted.exclude_suffixes)
            assert settings.require_complete_source is False, 'the completeness switch is in Export Settings now, so a reset leaves it alone'
            assert settings.git_state_commit_limit == 9, 'the Git History Limit is not an Advanced Filter, so a reset leaves it alone'
            assert not advanced_filters_differ(state)
            assert state.status_text.get() == "Advanced Filters reset to the 'archive' defaults.", state.status_text.get()
            assert (settings.max_file_bytes, settings.include_snapshot_zip, settings.workers, settings.include_git_state,
                    settings.output_dir_name) == (500000, False, 2, True, 'elsewhere'), 'nothing outside the filters changes'
            boxes = [w for w in fake_tk.REGISTRY if w.kind == 'Text' and inside(w, options_frame)]
            assert boxes[0].content == names_to_text(wanted.include_extensions), 'the boxes show the reset values'
            state.profile_var.set('standard')
            state.extensions_var.set('txt')
            reset.invoke()
            assert build_settings_from_state(state).include_extensions == settings_for_profile('standard').include_extensions
            assert state.status_text.get() == "Advanced Filters reset to the 'standard' defaults."
        ''', cores=4)

    def test_archive_scan_controls_are_on_the_options_tab_and_off_by_default(self):
        self.run_scenario('''
            box = labelled('Checkbutton', 'Scan Inside Archives')[0]
            assert inside(box, options_frame) and box.options['variable'] is state.scan_archives_var
            assert state.scan_archives_var.get() is False and build_settings_from_state(state).scan_archives is False
            entry = [w for w in fake_tk.REGISTRY if w.kind == 'Entry' and w.options.get('textvariable') is state.archive_depth_var][0]
            unlimited = [w for w in fake_tk.REGISTRY if w.kind == 'Checkbutton' and w.options.get('variable') is state.archive_unlimited_var][0]
            assert inside(entry, options_frame) and entry.master is unlimited.master
            assert not [w for w in fake_tk.REGISTRY if w.kind == 'Combobox' and inside(w, options_frame)], 'no drop-downs left on Options'
            assert entry.options['state'] == 'disabled' and unlimited.options['state'] == 'disabled', 'the depth does nothing while the scan is off'
            assert [w for w in fake_tk.REGISTRY if w.kind == 'Label' and w.options.get('text') == 'Unpack Nested Archives Down To:']
            assert state.archive_depth_var.get() == '10' and state.archive_unlimited_var.get() is False
            assert build_settings_from_state(state).archive_depth == 10
            state.scan_archives_var.set(True)
            assert entry.options['state'] == 'normal' and unlimited.options['state'] == 'normal'
            state.archive_unlimited_var.set(True)
            assert entry.options['state'] == 'disabled', 'the number is greyed out while Unlimited is ticked'
            assert state.archive_depth_var.get() == '10', 'the number stays for when Unlimited is unticked'
            built = build_settings_from_state(state)
            assert built.scan_archives is True and built.archive_depth == 'unlimited'
            state.custom_profile_var.set('Lister')
            fake_tk.buttons('Save Current As')[0].invoke()
            saved = storage.load_profile('Lister')
            assert saved.scan_archives is True and saved.archive_depth == 'unlimited'
            state.profile_var.set('standard')
            assert state.scan_archives_var.get() is False and state.archive_depth_var.get() == '10' and not state.archive_unlimited_var.get(), 'a built-in profile restores the defaults'
            fake_tk.buttons('Load Selected')[0].invoke()
            assert state.scan_archives_var.get() is True and state.archive_unlimited_var.get() is True
            state.archive_unlimited_var.set(False)
            assert entry.options['state'] == 'normal'
            for text, wanted in (('1', 1), (' 37 ', 37), ('99', 99), ('250', None), ('0', None), ('', None), ('ten', None)):
                state.archive_depth_var.set(text)
                if wanted is None:
                    try:
                        build_settings_from_state(state)
                    except ValueError as exc:
                        assert 'Unpack Nested Archives Down To must be a whole number from 1 to 99' in str(exc), exc
                    else:
                        raise AssertionError(text)
                else:
                    assert build_settings_from_state(state).archive_depth == wanted, text
        ''')

    def test_cpu_selector_lists_only_this_machines_cores(self):
        self.run_scenario('''
            combo = [w for w in fake_tk.REGISTRY if w.kind == 'Combobox' and w.options.get('textvariable') is state.workers_var][0]
            assert list(combo.options['values']) == ['Auto (4 cores)', '1 core', '2 cores', '3 cores', '4 cores'], combo.options['values']
            assert state.workers_var.get() == 'Auto (4 cores)'
            usage = [w for w in fake_tk.REGISTRY if w.kind == 'Label' and w.options.get('fg') == '#2f6fde'][0].options['textvariable']
            assert usage.get() == 'Using all 4 cores', usage.get()
            state.workers_var.set('3 cores')
            assert usage.get() == 'Using 3 of 4 cores', usage.get()
            assert build_settings_from_state(state).workers == 3
            state.custom_profile_var.set('Three')
            fake_tk.buttons('Save Current As')[0].invoke()
            state.profile_var.set('archive')
            assert state.workers_var.get() == 'Auto (4 cores)'
            fake_tk.buttons('Load Selected')[0].invoke()
            assert state.workers_var.get() == '3 cores'
            state.selected_folder.set(str(project))
            build_button.invoke()
            window.run_pending()
            manifest = (state.last_export_dir / 'PROJECT_MANIFEST.json').read_text(encoding='utf-8')
            assert '"workers": 3' in manifest, manifest[:400]
        ''', cores=4)

    def test_cpu_selector_caps_large_machines(self):
        self.run_scenario('''
            combo = [w for w in fake_tk.REGISTRY if w.kind == 'Combobox' and w.options.get('textvariable') is state.workers_var][0]
            values = list(combo.options['values'])
            assert values[0] == 'Auto (32 cores)' and values[-1] == '32 cores' and len(values) == 33, values
            notes = [w.options.get('text') or '' for w in fake_tk.REGISTRY if w.kind == 'Label']
            assert any('reports 64 cores' in t and 'up to 32' in t for t in notes)
            from gui.state import apply_settings_to_state
            wide = build_settings_from_state(state)
            wide.workers = 48
            apply_settings_to_state(state, wide)
            assert state.workers_var.get() == '32 cores'
        ''', cores=64)

    def test_single_core_machine(self):
        self.run_scenario('''
            combo = [w for w in fake_tk.REGISTRY if w.kind == 'Combobox' and w.options.get('textvariable') is state.workers_var][0]
            assert list(combo.options['values']) == ['Auto (1 core)', '1 core'], combo.options['values']
        ''', cores=1)

    def test_profile_saves_and_restores_everything_including_the_window(self):
        self.run_scenario('''
            import json
            state.custom_profile_var.set('Alice')
            state.selected_folder.set(str(project))
            state.extensions_var.set('py, bcc')
            state.exclude_dirs_var.set('build, tmp')
            state.exclude_files_var.set('.env, secret.txt')
            state.exclude_suffixes_var.set('.png, .zip')
            state.require_complete_var.set(False)
            state.git_limit_var.set('9')
            state.max_file_mb_var.set('0.000489')
            state.skipped_limit_var.set('7')
            state.include_zip_var.set(False)
            state.include_hashes_var.set(False)
            state.include_git_state_var.set(True)
            state.workers_var.set('2 cores')
            state.open_after_build_var.set(True)
            state.expert_mode_var.set(True)
            state.section_vars['exports_history'].set(False)
            state.section_vars['options_help'].set(False)
            before = build_settings_from_state(state)
            fake_tk.buttons('Save Current As')[0].invoke()
            entry = json.loads(storage.profiles_path().read_text(encoding='utf-8'))['profiles']['Alice']
            assert entry['window'] == {'open_after_build': True, 'hidden_sections': ['exports_history', 'options_help'],
                                       'expert_mode': True, 'project_folder': str(project)}, entry['window']
            assert entry['max_file_bytes'] == 489 and entry['workers'] == 2
            # the next person changes everything
            state.profile_var.set('standard')
            state.selected_folder.set('')
            state.open_after_build_var.set(False)
            state.expert_mode_var.set(False)
            for variable in state.section_vars.values():
                variable.set(True)
            state.extensions_var.set('txt')
            assert build_settings_from_state(state) != before
            fake_tk.buttons('Load Selected')[0].invoke()
            assert build_settings_from_state(state) == before
            assert state.selected_folder.get() == str(project) and state.open_after_build_var.get() is True
            assert state.expert_mode_var.get() is True and fake_tk.buttons('Expert Mode: On'), 'the profile turns Expert Mode back on'
            hidden = sorted(key for key, variable in state.section_vars.items() if not variable.get())
            assert hidden == ['exports_history', 'options_help'], hidden
            assert storage.load_preferences().hidden_sections == ('exports_history', 'options_help') and storage.load_preferences().open_after_build
            assert storage.load_preferences().expert_mode is True
            assert fake_tk.MESSAGES[-1][:2] == ('showinfo', 'Profile Loaded'), fake_tk.MESSAGES[-1]
            fake_tk.buttons('Delete Selected')[0].invoke()
            assert storage.list_profiles() == []
        ''', cores=4)

    def test_profile_folder_is_optional_and_skipped_when_missing(self):
        self.run_scenario('''
            state.selected_folder.set(str(project))
            state.custom_profile_var.set('Shared')
            state.profile_folder_var.set(False)
            fake_tk.buttons('Save Current As')[0].invoke()
            assert storage.load_profile_window('Shared').project_folder == ''
            state.selected_folder.set('/keep/this')
            fake_tk.buttons('Load Selected')[0].invoke()
            assert state.selected_folder.get() == '/keep/this'
            from export.settings import settings_for_profile
            storage.save_profile('Elsewhere', settings_for_profile('archive'), window=storage.ProfileWindow(storage.AppPreferences(), '/no/such/folder'))
            state.custom_profile_var.set('Elsewhere')
            fake_tk.buttons('Load Selected')[0].invoke()
            assert state.selected_folder.get() == '/keep/this'
            assert 'was not found on this computer' in fake_tk.MESSAGES[-1][2] and '/no/such/folder' in fake_tk.MESSAGES[-1][2]
        ''')

    def test_profile_without_a_window_half_leaves_window_choices_alone(self):
        self.run_scenario('''
            from export.settings import settings_for_profile
            wanted = settings_for_profile('standard')
            wanted.exclude_dirs.add('from_cli')
            storage.save_profile('Cli', wanted)
            state.open_after_build_var.set(True)
            state.section_vars['extras_git'].set(False)
            state.custom_profile_var.set('Cli')
            fake_tk.buttons('Load Selected')[0].invoke()
            assert 'from_cli' in build_settings_from_state(state).exclude_dirs
            assert state.open_after_build_var.get() is True and state.section_vars['extras_git'].get() is False
            assert 'saved without window choices' in fake_tk.MESSAGES[-1][2], fake_tk.MESSAGES[-1]
        ''')

    def test_performance_lives_on_extras_and_recent_exports_on_their_own_tab(self):
        self.run_scenario('''
            combo = [w for w in fake_tk.REGISTRY if w.kind == 'Combobox' and w.options.get('textvariable') is state.workers_var][0]
            assert inside(combo, extras_frame) and not inside(combo, options_frame)
            tree = [w for w in fake_tk.REGISTRY if w.kind == 'Treeview'][0]
            assert inside(tree, exports_frame) and not inside(tree, extras_frame) and not inside(tree, about_frame)
            for title in ('Git State', 'Performance', 'Custom Profiles'):
                assert all(inside(w, extras_frame) for w in labelled('LabelFrame', title)), title
            assert all(inside(w, exports_frame) and not inside(w, extras_frame) for w in labelled('LabelFrame', 'Recent Exports'))
            for text in ('Open Selected Export Folder', 'Refresh', 'Clear History'):
                assert all(inside(w, exports_frame) for w in fake_tk.buttons(text)), text
            assert not any(inside(w, about_frame) for w in fake_tk.REGISTRY if w.kind in ('Treeview', 'Button'))
        ''')

    def test_view_tab_hides_restores_and_remembers_sections(self):
        self.run_scenario('''
            boxes = {w.options['text']: w.options['variable'] for w in fake_tk.REGISTRY if w.kind == 'Checkbutton' and inside(w, view_frame)}
            assert list(boxes) == ['Profile description', 'List of generated files', 'Option descriptions',
                                   'Git State', 'Performance (CPU cores)', 'Custom Profiles',
                                   'Automatic Exports and Activity Log', 'Recent Exports'], list(boxes)
            history = labelled('LabelFrame', 'Recent Exports')[0].master
            note = labelled('Label', 'Counts lines for included text files.')[0]
            assert history.visible and note.visible
            boxes['Recent Exports'].set(False)
            boxes['Option descriptions'].set(False)
            assert history.visible is False and note.visible is False
            saved = storage.load_preferences()
            assert sorted(saved.hidden_sections) == ['exports_history', 'options_help'], saved
            fresh = make_gui_state()
            assert not fresh.section_vars['exports_history'].get() and fresh.section_vars['extras_git'].get()
            boxes['Recent Exports'].set(True)
            assert history.visible is True
            titles = ('Git State', 'Performance', 'Custom Profiles', 'Recent Exports')
            sections = [labelled('LabelFrame', title)[0].master for title in titles]
            assert all(section.visible for section in sections)
            for key in ('Git State', 'Performance (CPU cores)', 'Custom Profiles', 'Recent Exports'):
                boxes[key].set(False)
            assert all(section.visible is False for section in sections), [s.visible for s in sections]
            assert not [w for w in fake_tk.REGISTRY if w.kind == 'Label' and 'Every Extras section is hidden' in (w.options.get('text') or '')]
            fake_tk.buttons('Show Everything')[0].invoke()
            assert all(var.get() for var in state.section_vars.values()) and all(section.visible for section in sections)
            assert storage.load_preferences().hidden_sections == ()
        ''')

    def test_scrollbar_appears_only_when_content_overflows(self):
        self.run_scenario('''
            from types import SimpleNamespace
            from gui.widgets import scrollbar_needed
            assert scrollbar_needed(800, 500) and not scrollbar_needed(500, 500) and not scrollbar_needed(300, 500)
            assert not scrollbar_needed(800, 1)
            canvas = [w for w in fake_tk.REGISTRY if w.kind == 'Canvas' and inside(w, options_frame)][0]
            bar = [w for w in fake_tk.REGISTRY if w.kind == 'Scrollbar' and inside(w, options_frame)][0]
            content = [c for c in canvas.calls if c[0] == 'create_window'][0][2]['window']
            assert bar.visible is None
            def settle(view, wanted):
                canvas.dimensions.update(height=view, width=700)
                content.dimensions['reqheight'] = wanted
                content.fire('<Configure>')
            def wheel_steps():
                fake_tk.POINTER[0] = content
                handler = [c for c in canvas.calls if c[0] == 'bind_all' and c[1][0] == '<MouseWheel>'][-1][1][1]
                before = len([c for c in canvas.calls if c[0] == 'yview_scroll'])
                handler(SimpleNamespace(widget=canvas, x_root=0, y_root=0, delta=-120, num='??'))
                return len([c for c in canvas.calls if c[0] == 'yview_scroll']) - before
            settle(600, 900)
            assert bar.visible is True and canvas.options['scrollregion'] == (0, 0, 700, 900)
            assert wheel_steps() == 1
            settle(600, 400)
            assert bar.visible is False and canvas.options['scrollregion'] == (0, 0, 700, 600)
            assert ('yview_moveto', (0,), {}) in canvas.calls
            assert wheel_steps() == 0
            settle(600, 900)
            assert bar.visible is True
            settle(600, 600)
            assert bar.visible is False
            canvas.fire('<Configure>', width=640, height=600)
            assert ('itemconfig', (1,), {'width': 640}) in canvas.calls
            extras_canvas = [w for w in fake_tk.REGISTRY if w.kind == 'Canvas' and inside(w, extras_frame)][0]
            extras_bar = [w for w in fake_tk.REGISTRY if w.kind == 'Scrollbar' and inside(w, extras_frame)][0]
            extras_content = [c for c in extras_canvas.calls if c[0] == 'create_window'][0][2]['window']
            extras_content.dimensions['reqheight'] = 5000
            extras_canvas.fire('<Map>')
            assert extras_bar.visible is None, 'a tab Tk has not sized yet must not show a scrollbar'
            extras_canvas.dimensions.update(height=500, width=700)
            extras_canvas.fire('<Map>')
            assert extras_bar.visible is True
        ''')

    def test_the_wheel_scrolls_the_tab_under_the_pointer_wherever_it_is_in_the_tab(self):
        # Regression: the wheel was bound on the canvas's Enter and dropped on its Leave, which Tk
        # also sends when the pointer moves onto a label inside it, so a tab scrolled only with
        # the pointer on the scrollbar.
        self.run_scenario('''
            from types import SimpleNamespace
            from gui.widgets import wheel_units
            def area(frame):
                canvas = [w for w in fake_tk.REGISTRY if w.kind == 'Canvas' and inside(w, frame) and
                          [c for c in w.calls if c[0] == 'create_window']][0]
                content = [c for c in canvas.calls if c[0] == 'create_window'][0][2]['window']
                canvas.dimensions.update(height=500, width=700)
                content.dimensions['reqheight'] = 2000
                content.fire('<Configure>')
                return canvas
            options, extras = area(options_frame), area(extras_frame)
            for canvas in (options, extras):
                assert not [c for c in canvas.calls if c[0] == 'bind' and c[1][0] in ('<Enter>', '<Leave>')]
                assert '<Enter>' not in canvas.bindings and '<Leave>' not in canvas.bindings
            handlers = {c[1][0]: c[1][1] for c in options.calls if c[0] == 'bind_all'}
            assert set(handlers) == {'<MouseWheel>', '<Button-4>', '<Button-5>'}
            def scrolled(canvas):
                return [c[1][0] for c in canvas.calls if c[0] == 'yview_scroll']
            def wheel(over, sequence='<MouseWheel>', **fields):
                fake_tk.POINTER[0] = over
                event = dict(widget=options, x_root=10, y_root=10, delta=0, num='??')
                event.update(fields)
                handlers[sequence](SimpleNamespace(**event))
            deep_label = [w for w in fake_tk.REGISTRY if w.kind == 'Label' and inside(w, options_frame)][-1]
            wheel(deep_label, delta=-120)
            assert scrolled(options) == [1] and scrolled(extras) == [], 'a label deep in the Options tab scrolls the Options tab only'
            extras_label = [w for w in fake_tk.REGISTRY if w.kind == 'Label' and inside(w, extras_frame)][-1]
            wheel(extras_label, '<Button-4>', num=4)
            assert scrolled(extras) == [-1] and scrolled(options) == [1], 'the event goes to the tab under the pointer, not the one Tk sent it to'
            wheel(extras_label, '<Button-5>', num=5)
            wheel(extras_label, delta=-3)
            assert scrolled(extras) == [-1, 1, 1], 'Linux buttons and a small trackpad delta each move one unit'
            box = [w for w in fake_tk.REGISTRY if w.kind == 'Text' and inside(w, options_frame)][0]
            box.yview = lambda: (0.0, 0.5)
            wheel(box, delta=-120)
            assert scrolled(options) == [1], 'a text box with more to show keeps the wheel'
            box.yview = lambda: (0.0, 1.0)
            wheel(box, delta=-120)
            assert scrolled(options) == [1, 1], 'a text box that shows everything passes the wheel to the page'
            wheel(None, delta=-120)
            assert scrolled(options) == [1, 1, 1], 'over no widget, the widget the event arrived at decides'
            fake_tk.POINTER[0] = None
            assert wheel_units(SimpleNamespace(num='??', delta=360)) == -3 and wheel_units(SimpleNamespace(num='??', delta=0)) == 0
        ''')

    def test_hiding_a_section_gives_back_its_space_on_every_tab(self):
        self.run_scenario('''
            def extras_content():
                canvas = [w for w in fake_tk.REGISTRY if w.kind == 'Canvas' and inside(w, extras_frame)][0]
                return [c for c in canvas.calls if c[0] == 'create_window'][0][2]['window']
            def options_content():
                canvas = [w for w in fake_tk.REGISTRY if w.kind == 'Canvas' and inside(w, options_frame)][0]
                return [c for c in canvas.calls if c[0] == 'create_window'][0][2]['window']
            def exports_content():
                canvas = [w for w in fake_tk.REGISTRY if w.kind == 'Canvas' and inside(w, exports_frame)][0]
                return [c for c in canvas.calls if c[0] == 'create_window'][0][2]['window']
            outputs_label = [w for w in fake_tk.REGISTRY if w.kind == 'Label' and (w.options.get('text') or '').startswith('Generated outputs')][0]
            cases = [
                (state.section_vars['build_outputs'], outputs_label.master, build_frame),
                (state.expert_mode_var, labelled('LabelFrame', 'Advanced Filters')[0].master, options_content()),
                (state.section_vars['extras_git'], labelled('LabelFrame', 'Git State')[0].master, extras_content()),
                (state.section_vars['extras_performance'], labelled('LabelFrame', 'Performance')[0].master, extras_content()),
                (state.section_vars['extras_profiles'], labelled('LabelFrame', 'Custom Profiles')[0].master, extras_content()),
                (state.section_vars['exports_history'], labelled('LabelFrame', 'Recent Exports')[0].master, exports_content()),
            ]
            state.expert_mode_var.set(True)
            quick = labelled('LabelFrame', 'Quick Export')[0]
            description = [w for w in fake_tk.REGISTRY if w.kind == 'Label' and inside(w, quick) and w.options.get('textvariable') is not None][0]
            with_text = quick.requested_height()
            state.section_vars['build_profile_help'].set(False)
            assert quick.requested_height() < with_text and description.visible is False, 'the profile description left its space behind'
            state.section_vars['build_profile_help'].set(True)
            assert quick.requested_height() == with_text
            for number, (variable, section, tab) in enumerate(cases):
                holder = section.master
                shown_tab, shown_section = tab.winfo_reqheight(), section.requested_height()
                assert shown_section >= 20, (number, shown_section)
                variable.set(False)
                gap = holder.requested_height()
                assert gap <= 2, f'section {number}: an empty {gap}px gap is left where the section was'
                assert shown_tab - tab.winfo_reqheight() >= shown_section, (number, shown_tab, tab.winfo_reqheight(), shown_section)
                variable.set(True)
                assert tab.winfo_reqheight() == shown_tab, (number, 'showing it again must restore the layout exactly')
                assert section.visible is True
        ''')

    def test_hiding_every_section_of_a_tab_collapses_it_and_its_scrollbar(self):
        self.run_scenario('''
            canvas = [w for w in fake_tk.REGISTRY if w.kind == 'Canvas' and inside(w, extras_frame)][0]
            bar = [w for w in fake_tk.REGISTRY if w.kind == 'Scrollbar' and inside(w, extras_frame)][0]
            content = [c for c in canvas.calls if c[0] == 'create_window'][0][2]['window']
            keys = ('extras_git', 'extras_performance', 'extras_profiles', 'extras_automatic')
            full = content.winfo_reqheight()
            state.section_vars['extras_profiles'].set(False)
            without_history = content.winfo_reqheight()
            assert without_history < full, f'hiding Custom Profiles left the Extras content {full}px tall: no space was given back'
            state.section_vars['extras_profiles'].set(True)
            canvas.dimensions.update(height=(full + without_history) // 2, width=700)
            content.fire('<Configure>')
            assert bar.visible is True, 'all three sections are taller than the window'
            state.section_vars['extras_profiles'].set(False)
            content.fire('<Configure>')
            assert bar.visible is False, 'content now fits, so the scrollbar must go'
            for key in keys:
                state.section_vars[key].set(False)
            content.fire('<Configure>')
            intro = content.winfo_reqheight()
            assert intro < without_history / 2, (intro, without_history)
            assert canvas.options['scrollregion'][3] == canvas.winfo_height()
            for key in keys:
                state.section_vars[key].set(True)
            content.fire('<Configure>')
            assert content.winfo_reqheight() == full and bar.visible is True
        ''')

    def test_extras_tab_disappears_when_every_section_is_hidden(self):
        self.run_scenario('''
            import gui.window as main_gui
            from gui.state import SECTIONS
            fake_tk.REGISTRY.clear()
            keys = [key for key, tab, _label in SECTIONS if tab == 'Extras']
            def scenario(self):
                st = self._state
                notebook = [w for w in fake_tk.REGISTRY if w.kind == 'Notebook'][0]
                extras = [c[1][0] for c in notebook.calls if c[0] == 'add' and c[2].get('text') == 'Extras'][0]
                order = [c[2].get('text') for c in notebook.calls if c[0] == 'add']
                assert order == ['Build', 'Exports', 'Options', 'Extras', 'View', 'About'], order
                def tab_state():
                    return [c for c in notebook.calls if c[0] == 'tab' and c[1][0] is extras][-1][2]['state']
                assert tab_state() == 'normal'
                for key in keys[:-1]:
                    st.section_vars[key].set(False)
                    assert tab_state() == 'normal', key
                st.section_vars[keys[-1]].set(False)
                assert tab_state() == 'hidden'
                st.section_vars[keys[1]].set(True)
                assert tab_state() == 'normal'
                st.section_vars[keys[1]].set(False)
                assert tab_state() == 'hidden'
                view_button = [w for w in fake_tk.REGISTRY if w.kind == 'Button' and w.options.get('text') == 'Show Everything'][0]
                view_button.invoke()
                assert tab_state() == 'normal'
                self.destroy()
            fake_tk.Tk.mainloop = scenario
            real_make = main_gui.make_gui_state
            def capture():
                st = real_make()
                fake_tk.ROOT[-1]._state = st
                return st
            main_gui.make_gui_state = capture
            main_gui.run_gui()
        ''')

    def test_extras_tab_stays_hidden_at_next_launch(self):
        self.run_scenario('''
            import gui.window as main_gui
            from gui.state import SECTIONS
            keys = tuple(key for key, tab, _label in SECTIONS if tab == 'Extras')
            storage.save_preferences(storage.AppPreferences(hidden_sections=keys))
            fake_tk.REGISTRY.clear()
            def scenario(self):
                notebook = [w for w in fake_tk.REGISTRY if w.kind == 'Notebook'][0]
                extras = [c[1][0] for c in notebook.calls if c[0] == 'add' and c[2].get('text') == 'Extras'][0]
                states = [c[2]['state'] for c in notebook.calls if c[0] == 'tab' and c[1][0] is extras]
                assert states == ['hidden'], states
                self.destroy()
            fake_tk.Tk.mainloop = scenario
            main_gui.run_gui()
        ''')

    def test_hiding_a_section_keeps_its_setting(self):
        self.run_scenario('''
            state.include_git_state_var.set(True)
            state.section_vars['extras_git'].set(False)
            state.workers_var.set('2 cores')
            state.section_vars['extras_performance'].set(False)
            settings = build_settings_from_state(state)
            assert settings.include_git_state is True and settings.workers == 2
        ''', cores=4)

    def test_close_during_build_cancels_and_cleans_up(self):
        files = {f"f{i}.txt": "x" * 2000 for i in range(400)}
        self.run_scenario('''
            import gui.window as main_gui
            fake_tk.REGISTRY.clear()
            def scenario(self):
                st = self._state
                st.selected_folder.set(str(project))
                fake_tk.buttons('Build Project Context')[-1].invoke()
                self.protocols['WM_DELETE_WINDOW']()
                assert st.closing
                deadline = time.monotonic() + 60
                while not self.destroyed and time.monotonic() < deadline:
                    self.run_pending(timeout=60)
                assert self.destroyed and not st.jobs.busy
                exports = project / 'PROJECT_CONTEXT_EXPORTS'
                leftovers = [p.name for p in exports.iterdir()] if exports.exists() else []
                assert not any(n.startswith('.pch-') for n in leftovers), leftovers
            fake_tk.Tk.mainloop = scenario
            real_make = main_gui.make_gui_state
            def capture():
                st = real_make()
                fake_tk.ROOT[-1]._state = st
                return st
            main_gui.make_gui_state = capture
            main_gui.run_gui()
        ''', files=files)

    def test_profile_and_history_failures_show_dialogs(self):
        self.run_scenario('''
            from unittest import mock
            state.custom_profile_var.set('Review')
            with mock.patch('application.storage.save_profile', side_effect=TimeoutError('busy')):
                try:
                    fake_tk.buttons('Save Current As')[0].invoke()
                except TimeoutError:
                    raise AssertionError('busy settings folder escaped to the user')
        ''')


    def test_every_long_text_wraps_to_the_width_the_window_gives_it(self):
        # Regression: every note used a fixed wraplength (440 to 760 px), so in a narrower window the text ran
        # past the edge and was cut off. Now each long label follows its own width and the page grows taller.
        self.run_scenario('''
            from gui.widgets import INITIAL_WRAP, MIN_WRAP, WRAP_MARGIN
            wrapped = [w for w in fake_tk.REGISTRY if w.kind == 'Label' and 'wraplength' in w.options]
            assert len(wrapped) >= 14, len(wrapped)
            for label in wrapped:
                assert label.options['wraplength'] == INITIAL_WRAP, label.options
                assert '<Configure>' in label.bindings, 'a wrapping label must follow its width: ' + str(label.options.get('text'))
            for label in wrapped:
                label.fire('<Configure>', width=300)
                assert label.options['wraplength'] == 300 - WRAP_MARGIN, label.options['wraplength']
            for label in wrapped:
                label.fire('<Configure>', width=1)
                assert label.options['wraplength'] == 300 - WRAP_MARGIN, 'a label Tk has not placed yet (width 1) is ignored'
                label.fire('<Configure>', width=20)
                assert label.options['wraplength'] == MIN_WRAP, 'a sliver of a window never wraps one letter per line'
                label.fire('<Configure>', width=1000)
                assert label.options['wraplength'] == 1000 - WRAP_MARGIN, 'a wide window uses the room'
            assert not any(w.options.get('wraplength') in (440, 560, 640, 680, 700, 760) for w in fake_tk.REGISTRY if w.kind == 'Label')
            texts = ' '.join(str(w.options.get('text')) for w in wrapped)
            for expected in ('Counts lines', 'Nothing on this tab', 'Every export made', 'A no-dependency utility', 'Unselect anything'):
                assert expected in texts, expected
        ''')

    def test_wrapping_labels_are_placed_so_they_can_stretch(self):
        # A label only gets wider than its text if its container lets it: pack fill="x" or grid sticky="ew".
        self.run_scenario('''
            wrapped = [w for w in fake_tk.REGISTRY if w.kind == 'Label' and 'wraplength' in w.options and w.visible]
            assert wrapped
            for label in wrapped:
                options = label.pack_options
                stretches = options.get('fill') in ('x', 'both') or 'e' in str(options.get('sticky', ''))
                assert stretches, (label.options.get('text'), options)
            boxes = [w for w in fake_tk.REGISTRY if w.kind == 'Text' and inside(w, options_frame)]
            assert boxes and all(b.options.get('width') == 20 for b in boxes), 'the default 80-character width would force the page wider'
            assert all('e' in str(b.pack_options.get('sticky', '')) for b in boxes)
        ''')

    def test_the_git_history_limit_sits_under_git_state_on_the_extras_tab(self):
        self.run_scenario('''
            from export.settings import settings_for_profile
            entry = [w for w in fake_tk.REGISTRY if w.kind == 'Entry' and w.options.get('textvariable') is state.git_limit_var][0]
            git = labelled('LabelFrame', 'Git State')[0]
            assert inside(entry, git) and inside(entry, extras_frame) and not inside(entry, options_frame)
            checkbox = labelled('Checkbutton', 'Include Git State')[0]
            label = labelled('Label', 'Git History Limit:')[0]
            assert inside(label, git) and not inside(label, options_frame)
            assert label.master is checkbox.master and label.pack_options['row'] > checkbox.pack_options['row'], 'the limit is under the checkbox'
            assert not any(w.options.get('text') == 'Git History Limit:' and inside(w, options_frame) for w in fake_tk.REGISTRY)
            assert 'git_limit_var' not in __import__('gui.state', fromlist=['x']).ADVANCED_FILTER_VARS
            assert state.git_limit_var.get() == '5'
            state.git_limit_var.set('12')
            assert build_settings_from_state(state).git_state_commit_limit == 12
            state.git_limit_var.set('many')
            try:
                build_settings_from_state(state)
            except ValueError as exc:
                assert 'Git History Limit' in str(exc), exc
            else:
                raise AssertionError('a non-numeric limit must be rejected')
            state.git_limit_var.set('-3')
            assert build_settings_from_state(state).git_state_commit_limit == 0
            state.git_limit_var.set('12')
            state.custom_profile_var.set('Deep')
            fake_tk.buttons('Save Current As')[0].invoke()
            assert storage.load_profile('Deep').git_state_commit_limit == 12
            state.profile_var.set('standard')
            assert state.git_limit_var.get() == '5', 'a built-in profile restores the default limit'
            fake_tk.buttons('Load Selected')[0].invoke()
            assert state.git_limit_var.get() == '12'
        ''')

    def test_output_sections_are_nested_in_groups_and_reach_the_settings(self):
        self.run_scenario('''
            from export.settings import settings_for_profile
            outputs = labelled('LabelFrame', 'Included Output Sections')[0]
            assert inside(outputs, options_frame)
            expected = {
                'Overview': ['Include Table of Contents', 'Include Export Settings', 'Include File Type Summary', 'Include Largest Files'],
                'Listings': ['Include Folder Tree', 'Include File Index', 'Include Skipped File Details'],
                'File Contents': ['Include File Contents', 'Redact Secret Lines', 'Include SHA256 Hashes', 'Include Line Counts', 'Scan Inside Archives'],
                'Export Files': ['Create ZIP Snapshot', 'Timestamp Export Folder', 'Open Export Folder After Build'],
            }
            for title, labels in expected.items():
                group = labelled('LabelFrame', title)[0]
                assert group.master is outputs, title
                shown = [w.options['text'] for w in group.children if w.kind == 'Checkbutton']
                assert shown == labels, (title, shown)
            assert [w.options['text'] for w in outputs.children if w.kind == 'LabelFrame'] == list(expected)
            assert not [w for w in outputs.children if w.kind == 'Checkbutton'], 'every checkbox is inside a group'
            depth = [w for w in fake_tk.REGISTRY if w.kind == 'Entry' and w.options.get('textvariable') is state.archive_depth_var][0]
            assert depth.master.master is labelled('LabelFrame', 'File Contents')[0], 'the depth control sits with its checkbox'
            names = {'Include Table of Contents': 'include_table_of_contents', 'Include Export Settings': 'include_export_settings',
                     'Include File Type Summary': 'include_type_summary', 'Include Largest Files': 'include_largest_files'}
            archive = settings_for_profile('archive')
            assert all(getattr(archive, field) for field in names.values())
            built = build_settings_from_state(state)
            assert all(getattr(built, field) for field in names.values()), 'archive turns all four on'
            for label, field in names.items():
                box = labelled('Checkbutton', label)[0]
                box.options['variable'].set(False)
                assert getattr(build_settings_from_state(state), field) is False, label
                box.options['variable'].set(True)
            state.profile_var.set('standard')
            built = build_settings_from_state(state)
            assert (built.include_table_of_contents, built.include_export_settings, built.include_type_summary, built.include_largest_files) == (False, False, True, False)
            state.include_toc_var.set(True)
            state.include_largest_var.set(True)
            state.custom_profile_var.set('Overview')
            fake_tk.buttons('Save Current As')[0].invoke()
            state.profile_var.set('archive')
            state.include_toc_var.set(False)
            fake_tk.buttons('Load Selected')[0].invoke()
            built = build_settings_from_state(state)
            assert (built.include_table_of_contents, built.include_export_settings, built.include_type_summary, built.include_largest_files) == (True, False, True, True)
            assert storage.load_profile('Overview') == built
        ''')

    def test_the_exports_tab_hides_when_its_section_is_hidden_and_remembers_the_old_key(self):
        self.run_scenario('''
            import gui.window as main_gui
            fake_tk.REGISTRY.clear()
            storage.save_preferences(storage.AppPreferences(hidden_sections=('extras_history',)))
            def scenario(self):
                st = self._state
                assert st.section_vars['exports_history'].get() is False, 'the key v4.6.0 saved for Recent Exports still hides it'
                notebook = [w for w in fake_tk.REGISTRY if w.kind == 'Notebook'][0]
                exports = [c[1][0] for c in notebook.calls if c[0] == 'add' and c[2].get('text') == 'Exports'][0]
                states = lambda: [c[2]['state'] for c in notebook.calls if c[0] == 'tab' and c[1][0] is exports]
                assert states() == ['hidden'], states()
                st.section_vars['exports_history'].set(True)
                assert states()[-1] == 'normal'
                st.section_vars['exports_history'].set(False)
                assert states()[-1] == 'hidden'
                assert storage.load_preferences().hidden_sections == ('exports_history',), 'the new key replaces the old one on the next save'
                [w for w in fake_tk.REGISTRY if w.kind == 'Button' and w.options.get('text') == 'Show Everything'][0].invoke()
                assert states()[-1] == 'normal'
                self.destroy()
            fake_tk.Tk.mainloop = scenario
            real_make = main_gui.make_gui_state
            def capture():
                st = real_make()
                fake_tk.ROOT[-1]._state = st
                return st
            main_gui.make_gui_state = capture
            main_gui.run_gui()
        ''')

    def test_the_exports_tab_lists_exports_and_says_where_the_selected_one_is(self):
        self.run_scenario('''
            tree = [w for w in fake_tk.REGISTRY if w.kind == 'Treeview'][0]
            assert tree.bindings.get('<<TreeviewSelect>>'), 'selecting a row updates the details line'
            columns = [c for c in tree.calls if c[0] == 'column']
            assert columns and all(c[2].get('minwidth', 0) >= 40 for c in columns), 'columns can shrink below their text'
            assert [c[2].get('stretch') for c in columns if c[1][0] == 'root'] == [True]
            assert any(w.kind == 'Scrollbar' and w.options.get('orient') == 'horizontal' and inside(w, exports_frame) for w in fake_tk.REGISTRY)
            export_dir = project / 'PROJECT_CONTEXT_EXPORTS' / 'one'
            export_dir.mkdir(parents=True)
            storage.append_history_entry(storage.HistoryEntry('2026-12-16 12:00:00 +0000', str(project), 'archive', str(export_dir), 7, 2, 1234))
            fake_tk.buttons('Refresh')[0].invoke()
            item = tree.get_children()[0]
            tree.selected = (item,)
            details = [w for w in fake_tk.REGISTRY if w.kind == 'Label' and inside(w, exports_frame) and w.options.get('textvariable') is not None][-1]
            assert details.options['textvariable'].get() == ''
            tree.fire('<<TreeviewSelect>>')
            text = details.options['textvariable'].get()
            assert str(export_dir) in text and '7 files included, 2 skipped, 1234 bytes.' in text, text
            fake_tk.buttons('Refresh')[0].invoke()
            assert details.options['textvariable'].get() == '', 'refreshing clears the selection details'
        ''')

    def test_only_folders_are_ever_opened(self):
        # os.startfile runs whatever it is given. The history file is plain JSON in a roaming profile, so an
        # edited entry that points at a program must be refused, not launched.
        self.run_scenario('''
            import os
            from unittest import mock
            from gui.widgets import open_folder
            program = project / 'tool.exe'
            program.write_text('MZ', encoding='utf-8')
            folder = project / 'PROJECT_CONTEXT_EXPORTS'
            folder.mkdir()
            with mock.patch.object(os, 'startfile', create=True) as startfile:
                open_folder(program)
                assert not startfile.called, 'a file was handed to startfile'
                assert fake_tk.MESSAGES[-1][:2] == ('showerror', 'Open Folder Failed'), fake_tk.MESSAGES[-1]
                open_folder(project / 'missing')
                assert not startfile.called and fake_tk.MESSAGES[-1][:2] == ('showerror', 'Open Folder Failed')
                open_folder(folder)
                assert startfile.call_count == 1 and Path(startfile.call_args[0][0]) == folder
                startfile.reset_mock()
                storage.append_history_entry(storage.HistoryEntry('2026-12-16 12:00:00 +0000', str(project), 'archive', str(program), 1, 0, 3))
                fake_tk.buttons('Refresh')[0].invoke()
                tree = [w for w in fake_tk.REGISTRY if w.kind == 'Treeview'][0]
                tree.selected = (tree.get_children()[0],)
                fake_tk.buttons('Open Selected Export Folder')[0].invoke()
                assert not startfile.called, 'the Exports tab opened a file named in the history'
                assert fake_tk.MESSAGES[-1][:2] == ('showerror', 'Folder Not Found'), fake_tk.MESSAGES[-1]
            with mock.patch.object(os, 'startfile', None, create=True):
                open_folder(folder)
                assert fake_tk.MESSAGES[-1][:2] == ('showinfo', 'Open Folder') and str(folder) in fake_tk.MESSAGES[-1][2], 'no os.startfile (macOS, Linux): the path is shown'
            with mock.patch.object(os, 'startfile', create=True, side_effect=OSError('refused')):
                open_folder(folder)
                assert fake_tk.MESSAGES[-1][:2] == ('showerror', 'Open Folder Failed') and 'refused' in fake_tk.MESSAGES[-1][2]
        ''')

    def test_custom_profiles_say_what_happened_in_the_status_bar(self):
        self.run_scenario('''
            state.custom_profile_var.set('Shared')
            fake_tk.buttons('Save Current As')[0].invoke()
            assert state.status_text.get() == "Saved custom profile 'Shared'.", state.status_text.get()
            state.profile_var.set('standard')
            fake_tk.buttons('Load Selected')[0].invoke()
            assert state.status_text.get() == "Loaded custom profile 'Shared' (based on 'archive').", state.status_text.get()
            fake_tk.buttons('Delete Selected')[0].invoke()
            assert state.status_text.get() == "Deleted custom profile 'Shared'.", state.status_text.get()
        ''')

    def test_every_setting_survives_the_window_in_both_directions(self):
        # Any ScanSettings put into the window's controls must come back out of build_settings_from_state
        # unchanged, or a custom profile (which is built from the window) silently drifts.
        self.run_scenario('''
            import random
            import gui.state as gs
            from export.settings import ScanSettings, settings_for_profile
            rng = random.Random(7)
            extensions = ['.py', '.md', '.bcc', '.led', '.x1', '.env.example', '.a_b']
            names = ['build', 'node modules', 'S\\u00e9ance', 'a-b', '.hidden', 'x y']
            for index in range(120):
                s = settings_for_profile(rng.choice(['standard', 'archive']))
                s.include_extensions = set(rng.sample(extensions, rng.randint(1, 5)))
                s.exclude_dirs = set(rng.sample(names, rng.randint(0, 4)))
                s.exclude_files = set(rng.sample(names, rng.randint(0, 3)))
                s.exclude_suffixes = set(rng.sample(extensions, rng.randint(0, 3)))
                s.max_file_bytes = rng.choice([1, 489, 1000, 250000, 2000000, 123456789])
                s.max_total_bytes = rng.choice([1, 999, 5000000, 10 ** 10])
                s.skipped_details_limit = rng.choice([0, 7, 1000])
                s.git_state_commit_limit = rng.choice([0, 1, 5, 99])
                s.workers = rng.choice(['auto', 1, 2, 3])
                s.archive_depth = rng.choice([1, 2, 10, 99, 'unlimited'])
                s.output_dir_name = rng.choice(['PROJECT_CONTEXT_EXPORTS', 'my exports', 'out/deep'])
                s.max_context_chars = rng.choice([0, 10000, 123456, 10 ** 9])
                s.max_memory_percent = rng.choice([1, 30, 60, 100])
                s.max_memory_mb = rng.choice([0, 0, 64, 4000])
                for name in ScanSettings.__dataclass_fields__:
                    if isinstance(getattr(s, name), bool):
                        setattr(s, name, rng.random() < 0.5)
                state.profile_var.set(s.profile)
                gs.apply_settings_to_state(state, s)
                got = build_settings_from_state(state)
                assert got == s, (index, {k: (getattr(s, k), getattr(got, k)) for k in s.__dataclass_fields__ if getattr(s, k) != getattr(got, k)})
                state.custom_profile_var.set('Fuzz')
                fake_tk.buttons('Save Current As')[0].invoke()
                fake_tk.ASK_ANSWER[0] = True
                assert storage.load_profile('Fuzz') == s, index
                state.profile_var.set('standard' if s.profile == 'archive' else 'archive')
                fake_tk.buttons('Load Selected')[0].invoke()
                assert build_settings_from_state(state) == s, index
        ''', cores=4)

    def test_character_limit_and_completeness_sit_in_export_settings(self):
        self.run_scenario('''
            from gui.state import advanced_filters_differ
            assert state.expert_mode_var.get() is False
            entries = [w for w in fake_tk.REGISTRY if w.kind == 'Entry' and w.options.get('textvariable') is state.max_chars_var]
            labels = [w for w in fake_tk.REGISTRY if w.kind == 'Label' and w.options.get('text') == 'Max Characters per Context File:']
            assert entries and labels and entries[0].master is labels[0].master and labels[0].master.options.get('text') == 'Export Settings'
            boxes = [w for w in fake_tk.REGISTRY if w.kind == 'Checkbutton' and w.options.get('variable') is state.require_complete_var]
            assert len(boxes) == 1 and boxes[0].master.options.get('text') == 'Export Settings', 'one completeness switch, in Export Settings'
            assert boxes[0].visible, 'shown without Expert Mode'
            assert state.max_chars_var.get() == '0' and build_settings_from_state(state).max_context_chars == 0
            for text, wanted in (('', 0), ('25,000', 25000), (' 10000 ', 10000), ('1_000_000', 1000000)):
                state.max_chars_var.set(text)
                assert build_settings_from_state(state).max_context_chars == wanted, text
            state.require_complete_var.set(False)
            assert not advanced_filters_differ(state), 'the completeness switch is no longer an Advanced Filter'
            state.max_chars_var.set('500')
            state.selected_folder.set(str(project))
            build_button.invoke()
            assert state.jobs.thread is None and fake_tk.MESSAGES[-1][:2] == ('showwarning', 'Build Stopped'), fake_tk.MESSAGES[-1]
            assert '10,000' in fake_tk.MESSAGES[-1][2]
            state.max_chars_var.set('10000')
            state.profile_var.set('standard')
            assert state.max_chars_var.get() == '0' and state.require_complete_var.get() is False
            state.profile_var.set('archive')
            assert state.require_complete_var.get() is True
        ''')

    def test_memory_limit_is_typed_in_percent_or_mb(self):
        self.run_scenario('''
            import gui.options_tab
            entry = [w for w in fake_tk.REGISTRY if w.kind == 'Entry' and w.options.get('textvariable') is state.memory_value_var][0]
            radios = [w for w in fake_tk.REGISTRY if w.kind == 'Radiobutton' and w.options.get('variable') is state.memory_unit_var]
            assert [r.options['text'] for r in radios] == ['% of memory', 'MB']
            assert entry.master.master.options.get('text') == 'Export Settings' and all(r.master is entry.master for r in radios)
            assert (state.memory_value_var.get(), state.memory_unit_var.get()) == ('60', '%')
            built = build_settings_from_state(state)
            assert (built.max_memory_percent, built.max_memory_mb) == (60, 0)
            for text, wanted in (('1', 1), ('100', 100), (' 75% ', 75)):
                state.memory_value_var.set(text)
                assert build_settings_from_state(state).max_memory_percent == wanted, text
            for text in ('0', '101', '', 'lots', '50.5'):
                state.memory_value_var.set(text)
                try:
                    build_settings_from_state(state)
                except ValueError as exc:
                    assert 'Memory Limit in % must be a whole number from 1 to 100' in str(exc), exc
                else:
                    raise AssertionError(text)
            state.memory_value_var.set('40')
            radios[1].invoke()
            total = gui.options_tab.total_memory_bytes()
            assert state.memory_unit_var.get() == 'MB'
            assert state.memory_value_var.get() == str(max(64, round(total / 1e6 * 40 / 100))), 'switching shows the same limit in MB'
            state.memory_value_var.set('2,000')
            built = build_settings_from_state(state)
            assert (built.max_memory_percent, built.max_memory_mb) == (60, 2000), 'an MB limit keeps the loaded percent'
            radios[0].invoke()
            assert state.memory_value_var.get() == str(max(1, min(100, round(2000 * 100 / (total / 1e6)))))
            radios[1].invoke()
            state.memory_value_var.set('63')
            try:
                build_settings_from_state(state)
            except ValueError as exc:
                assert 'Memory Limit in MB must be a whole number of at least 64' in str(exc), exc
            else:
                raise AssertionError('63 MB')
            state.memory_value_var.set('3000')
            state.custom_profile_var.set('Small')
            fake_tk.buttons('Save Current As')[0].invoke()
            assert storage.load_profile('Small').max_memory_mb == 3000
            state.profile_var.set('standard')
            assert (state.memory_value_var.get(), state.memory_unit_var.get()) == ('60', '%'), 'a built-in profile restores 60%'
            fake_tk.buttons('Load Selected')[0].invoke()
            assert (state.memory_value_var.get(), state.memory_unit_var.get()) == ('3000', 'MB'), 'loading sets the unit, then the value'
        ''')

    def test_automatic_exports_save_run_and_log(self):
        self.run_scenario('''
            from application import activity, schedule
            frame = labelled('LabelFrame', 'Automatic Exports')[0]
            hours, folder = [w for w in fake_tk.REGISTRY if w.kind == 'Entry' and inside(w, frame)]
            enabled = [w for w in fake_tk.REGISTRY if w.kind == 'Checkbutton' and inside(w, frame)][0]
            log_label = [w for w in fake_tk.REGISTRY if w.kind == 'Label' and 'textvariable' in w.options and inside(w, labelled('LabelFrame', 'Activity Log')[0])][0]
            assert 'Nothing logged yet' in log_label.options['textvariable'].get()
            enabled.options['variable'].set(True)
            hours.options['textvariable'].set('0.1')
            fake_tk.buttons('Save Automatic Exports')[0].invoke()
            assert fake_tk.MESSAGES[-1][:2] == ('showwarning', 'Invalid Interval') and not schedule.load().enabled
            hours.options['textvariable'].set('6')
            fake_tk.buttons('Save Automatic Exports')[0].invoke()
            assert fake_tk.MESSAGES[-1][:2] == ('showwarning', 'Folder Not Found') and not schedule.load().enabled
            state.selected_folder.set(str(project))
            fake_tk.buttons('Use Build Tab Folder')[0].invoke()
            count = len(fake_tk.MESSAGES)
            fake_tk.buttons('Save Automatic Exports')[0].invoke()
            plan = schedule.load()
            assert plan.enabled and plan.every_hours == 6 and plan.project_folder == str(project) and plan.last_run == 0
            state.automatic_tick()
            window.run_pending()
            assert len(fake_tk.MESSAGES) == count, 'an automatic export shows no dialog'
            assert state.status_text.get().startswith('Automatic export finished'), state.status_text.get()
            assert schedule.load().last_run > 0
            exports = list((project / 'PROJECT_CONTEXT_EXPORTS').iterdir())
            assert len(exports) == 1, exports
            state.automatic_tick()
            window.run_pending()
            assert len(list((project / 'PROJECT_CONTEXT_EXPORTS').iterdir())) == 1, 'not due again for 6 hours'
            fake_tk.buttons('Run Automatic Export Now')[0].invoke()
            window.run_pending()
            assert len(list((project / 'PROJECT_CONTEXT_EXPORTS').iterdir())) == 2
            text = log_label.options['textvariable'].get()
            assert text.count('EXPORT_DONE') == 2 and 'source=automatic' in text and 'AUTO_SCHEDULE' in text, text
            assert text.splitlines()[0].split('  ')[1] == 'EXPORT_DONE', 'the newest line is at the top'
            assert storage.load_history()[0].export_dir == str(state.last_export_dir)
        ''')

    def test_more_output_sections_are_expert_only_and_reach_the_settings(self):
        self.run_scenario('''
            from gui.state import EXPERT_OUTPUT_VARS
            from gui.options_tab import EXPERT_CUSTOM_NOTE, EXPERT_OFF_NOTE
            frames = [w for w in fake_tk.REGISTRY if w.kind == 'LabelFrame' and w.options.get('text') == 'More Output Sections']
            assert len(frames) == 1
            holder = frames[0].master
            assert holder.visible is False, 'hidden until Expert Mode is on'
            state.expert_mode_var.set(True)
            assert holder.visible is True
            labels = {w.options.get('text') for w in fake_tk.REGISTRY if w.kind == 'Checkbutton' and inside(w, frames[0])}
            assert labels == {'Include Export Summary', 'Include Source Completeness Check', 'Include Skip Reason Summary',
                              'Write PROJECT_MANIFEST.json', 'Write PROJECT_SUMMARY.txt'}, labels
            for variable, field in EXPERT_OUTPUT_VARS:
                assert getattr(build_settings_from_state(state), field) is True
                getattr(state, variable).set(False)
                assert getattr(build_settings_from_state(state), field) is False, field
            state.expert_mode_var.set(False)
            notes = [w for w in fake_tk.REGISTRY if w.kind == 'Label' and w.options.get('text') in (EXPERT_CUSTOM_NOTE, EXPERT_OFF_NOTE)]
            assert notes and notes[0].options['text'] == EXPERT_CUSTOM_NOTE, 'hidden switches that are off are announced'
            state.profile_var.set('standard')
            assert all(getattr(state, variable).get() for variable, _ in EXPERT_OUTPUT_VARS), 'picking a profile turns them back on'
            assert notes[0].options['text'] == EXPERT_OFF_NOTE
        ''')

    def test_the_exports_tab_filters_removes_and_reuses_entries(self):
        self.run_scenario('''
            import os
            from unittest import mock
            from gui.exports_tab import folder_contents
            tree = [w for w in fake_tk.REGISTRY if w.kind == 'Treeview'][0]
            fake_tk.buttons('Remove From List')[0].invoke()
            assert fake_tk.MESSAGES[-1][:2] == ('showinfo', 'No Selection'), 'nothing selected says so'
            tree.selected = (tree.get_children()[0],)
            fake_tk.buttons('Open Selected Export Folder')[0].invoke()
            assert fake_tk.MESSAGES[-1][:2] == ('showinfo', 'No Selection'), 'the placeholder row is not an export'
            one = project / 'PROJECT_CONTEXT_EXPORTS' / 'one'
            two = project / 'PROJECT_CONTEXT_EXPORTS' / 'two'
            for folder in (one, two):
                folder.mkdir(parents=True)
            for name in ('PROJECT_CONTEXT.md', 'PROJECT_CONTEXT_2.md', 'PROJECT_CONTEXT_3.md', 'PROJECT_MANIFEST.json'):
                (one / name).write_text('x', encoding='utf-8')
            (one / 'PROJECT_SNAPSHOT.zip').write_bytes(b'z' * 250_000)
            other = project.parent / 'other_project'
            other.mkdir()
            storage.append_history_entry(storage.HistoryEntry('2026-12-18 09:00:00 +0000', str(other), 'standard', str(two), 1, 0, 10))
            storage.append_history_entry(storage.HistoryEntry('2026-12-19 09:00:00 +0000', str(project), 'archive', str(one), 4, 2, 2_500_000))
            fake_tk.buttons('Refresh')[0].invoke()
            assert len(tree.get_children()) == 2
            assert tree.items[tree.get_children()[0]][4] == '2.5 MB', tree.items[tree.get_children()[0]]
            assert folder_contents(one) == 'Holds PROJECT_CONTEXT.md in 3 parts, PROJECT_MANIFEST.json, PROJECT_SNAPSHOT.zip (250.0 KB).', folder_contents(one)
            assert folder_contents(project / 'gone') == 'The folder no longer exists (it was moved or deleted).'
            filters = [w for w in fake_tk.REGISTRY if w.kind == 'Entry' and inside(w, exports_frame)]
            filters[0].options['textvariable'].set('standard')
            assert len(tree.get_children()) == 1 and tree.items[tree.get_children()[0]][1] == 'standard'
            filters[0].options['textvariable'].set('nothing matches this')
            assert tree.items[tree.get_children()[0]][0] == 'No export matches the filter.'
            filters[0].options['textvariable'].set('')
            tree.selected = (tree.get_children()[0],)
            tree.fire('<<TreeviewSelect>>')
            fake_tk.buttons('Copy Folder Path')[0].invoke()
            assert ('clipboard_append', (str(one),), {}) in tree.calls and state.status_text.get() == 'Export folder path copied.'
            state.selected_folder.set('')
            fake_tk.buttons('Use This Project Folder')[0].invoke()
            assert state.selected_folder.get() == str(project)
            with mock.patch.object(os, 'startfile', create=True) as startfile:
                fake_tk.buttons('Open Context File')[0].invoke()
                assert startfile.call_count == 1 and Path(startfile.call_args[0][0]) == one / 'PROJECT_CONTEXT.md'
                from gui.widgets import open_output_file
                startfile.reset_mock()
                open_output_file(one / 'PROJECT_SNAPSHOT.zip')
                open_output_file(project / 'sample.py')
                assert not startfile.called, 'only the export text files are ever opened'
                assert fake_tk.MESSAGES[-1][:2] == ('showerror', 'Open File Failed')
                tree.fire('<Double-1>')
                assert startfile.call_count == 1 and Path(startfile.call_args[0][0]) == one, 'a double-click opens the folder'
            fake_tk.ASK_ANSWER[0] = True
            fake_tk.buttons('Remove From List')[0].invoke()
            assert [e.export_dir for e in storage.load_history()] == [str(two)] and one.is_dir(), 'the entry goes, the folder stays'
            assert len(tree.get_children()) == 1
        ''')


class JobRunnerTests(unittest.TestCase):
    def test_result_error_and_overlap(self):
        runner = JobRunner()
        runner.start(lambda cancel, emit: 42)
        runner.thread.join(10)
        self.assertEqual(list(runner.drain()), [("done", 42)])

        def fail(cancel, emit):
            raise ValueError("fixture")
        runner.start(fail)
        runner.thread.join(10)
        kind, payload = list(runner.drain())[0]
        self.assertEqual(kind, "error")
        self.assertIsInstance(payload, ValueError)

        gate = Event()
        runner.start(lambda cancel, emit: gate.wait(10))
        try:
            with self.assertRaises(RuntimeError):
                runner.start(lambda cancel, emit: None)
        finally:
            gate.set()
            runner.thread.join(10)


if __name__ == "__main__":
    unittest.main()
