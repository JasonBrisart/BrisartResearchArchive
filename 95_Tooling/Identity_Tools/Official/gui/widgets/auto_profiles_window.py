"""
File: gui/widgets/auto_profiles_window.py

Purpose
-------
The Automatic Profiles window (Biometrics tab > Automatic Profiles...): the
on/off switch with its storage notice, where profiles are stored, the
linked folders that are sorted into profiles, and every automatic profile
with its own "storing" switch, rename and delete. Also the shared steps the
Live View and the Biometrics tab use: asking before automatic profiles are
turned on, telling the user nothing was deleted when they are turned off,
and syncing the linked folders.

Public interface:
- class AutoProfilesWindow(tk.Toplevel)(master, biometrics_tab).
- VAULT_NEEDED -- the message shown when a sync is asked for with no vault
  unlocked; run_sync() saves nothing until biometrics_tab.vault_unlocked().
- ask_to_enable(parent) -> bool -- the storage notice (first time only),
  then the storage folder; turns automatic profiles on when accepted.
- disable(parent) -- turns them off and says that nothing was deleted and
  where the profiles stay.
- run_sync(parent, biometrics_tab, quiet_when_empty=False, on_done=None) --
  plan the new files in the linked folders, show the plan, ask (when "ask
  before each new profile" is on) and save.
- plan_text(paths, result) -> str -- the plan as shown to the user.

Communication / relationships
-----------------------------
Depends on: biometrics.engine.profile_storage, auto_profiles;
gui.core.busy.run_in_background; gui.widgets.dialogs (TextPromptDialog,
TextViewDialog); gui.widgets.photo_library_window (open_photos: double-click a
profile, or Photos..., to see its pictures); gui.core.constants (APP_TITLE).
Uses from the Biometrics tab: identity_source(), main_store(),
refresh_list(), unlocked_key() (through the Photos window).
Imported by: gui/tabs/tab_biometrics.py, gui/widgets/live_view.py.
Covered by tests: gui/tests/test_auto_profiles_window.py (plan_text and the
enable/disable steps with message boxes replaced).

Settings / parameters
---------------------
All choices are kept by biometrics/engine/profile_storage.py; this window
has none of its own.

Edge cases
----------
- The keyring must be unlocked to sync, rename or list modalities; the
  window says so instead of failing.
- Cancelling the storage notice leaves automatic profiles off; cancelling
  the folder question keeps the default folder.
- Automatic profiles made by 1.30.0 in the enrolled-identities store
  (auto-NNNN) are listed too, marked "identities", and can be deleted
  here.

Known limitations
-----------------
- A sync runs behind the busy dialog; large folders keep the window busy
  until the plan is ready (see profile_storage).
- Not exercised against a real display in development (no Tk there); the
  helpers are unit-tested.

Examples
--------
::

    AutoProfilesWindow(root, biometrics_tab)
"""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from biometrics.engine import auto_profiles, profile_storage
from gui.core.busy import run_in_background
from gui.core.constants import APP_TITLE
from gui.widgets.dialogs import TextPromptDialog, TextViewDialog
from gui.widgets.photo_library_window import open_photos

NOTICE = (
    "Automatic profiles keep a sealed biometric template of every person Identity Tools does not "
    "recognise -- from the camera in Live View and from files in the folders you link -- and add later "
    "matches to the profiles they match.\n\n"
    "Only turn this on where the people involved have agreed to it.\n\n"
    "Turning it off later stops anything new being stored. It never deletes anything: profiles stay "
    "in the storage folder until you delete them, and you can turn storing off for any one person.\n\n"
    "Turn automatic profiles on?")


VAULT_NEEDED = ("Profiles are only saved while a vault is unlocked. Unlock a vault on the Vault tab, then "
                "try again. Live View's Demo mode shows matches without saving anything.")


def ask_to_enable(parent) -> bool:
    values = profile_storage.load()
    if not values["agreed"]:
        if not messagebox.askyesno(APP_TITLE, NOTICE, parent=parent):
            return False
        default = profile_storage.location(dict(values, location=""))
        if not messagebox.askyesno(
                APP_TITLE, f"Store automatic profiles in\n\n{default}\n\nNo lets you choose another folder.",
                parent=parent):
            chosen = filedialog.askdirectory(parent=parent, title="Folder for automatic profiles")
            values["location"] = chosen or ""
        values["agreed"] = True
    values["ask_each"] = messagebox.askyesno(
        APP_TITLE, "How should new profiles be made?\n\nYes -- ask me before each new profile is saved.\n"
                   "No -- save new profiles automatically.\n\nThis can be changed at any time in "
                   "Biometrics > Automatic Profiles.", parent=parent)
    values["enabled"] = True
    profile_storage.save(values)
    return True


def disable(parent):
    values = profile_storage.update(enabled=False)
    try:
        count = len(profile_storage.open_store(values).list_identity_ids())
    except OSError:
        count = 0
    messagebox.showinfo(APP_TITLE, f"Automatic profiles are off. Nothing was deleted: {count} profile(s) stay in "
                                   f"{profile_storage.location(values)}. Turn it back on at any time.", parent=parent)


def plan_text(paths, result) -> str:
    counts = {}
    for row in result["rows"]:
        counts[row["decision"]] = counts.get(row["decision"], 0) + 1
    lines = [f"{len(paths)} new file(s): " + (", ".join(f"{n} {d}" for d, n in sorted(counts.items())) or "none"), ""]
    for person in result["people"]:
        files = ", ".join(f"{len(v)} {m}" for m, v in sorted(person["files"].items()))
        lines.append(f"{person['label']}{' (new)' if person['new'] else ''}: {files}")
    lines.append("")
    lines += [f"{r['decision']:<10} {r['modality'] or '-':<13} {r['label'] or '-':<14} {r['percent']:>3}%  {r['path']}"
              + (f"  -- {r['reason']}" if r["reason"] else "") for r in result["rows"]]
    return "\n".join(lines)


def run_sync(parent, biometrics_tab, quiet_when_empty=False, on_done=None):
    values = profile_storage.load()
    if not values["enabled"]:
        messagebox.showinfo(APP_TITLE, "Turn automatic profiles on first.", parent=parent)
        return
    if not biometrics_tab.vault_unlocked():
        if not quiet_when_empty:
            messagebox.showinfo(APP_TITLE, VAULT_NEEDED, parent=parent)
        return
    try:
        records, key, store = biometrics_tab.identity_source()
    except ValueError as exc:
        messagebox.showerror(APP_TITLE, str(exc), parent=parent)
        return
    ids = [r["identity_id"] for r in records]

    def work():
        return profile_storage.plan_sync(values, records, key, ids)

    def save(result):
        def done(report):
            biometrics_tab.refresh_list()
            TextViewDialog(parent, "Automatic Profiles -- saved", "\n".join(report) or "Nothing to save.")
            if on_done:
                on_done()
        run_in_background(parent, lambda: profile_storage.apply_sync(values, result, store, key, records,
                                                                          main_store=biometrics_tab.main_store()), done,
                          lambda exc: messagebox.showerror(APP_TITLE, str(exc), parent=parent), "Saving profiles...")

    def planned(value):
        paths, result = value
        if not paths:
            if not quiet_when_empty:
                messagebox.showinfo(APP_TITLE, "No new files in the linked folders.", parent=parent)
            return
        if not values["ask_each"]:
            save(result)
            return
        TextViewDialog(parent, "Automatic Profiles -- plan", plan_text(paths, result))
        new = sum(1 for p in result["people"] if p["new"])
        if result["people"] and messagebox.askyesno(
                APP_TITLE, f"Save this? {new} new profile(s); "
                           f"{len(result['people']) - new} existing profile(s) get the files that match them.",
                parent=parent):
            save(result)

    run_in_background(parent, work, planned, lambda exc: messagebox.showerror(APP_TITLE, str(exc), parent=parent),
                      "Reading and comparing the new files...")


class AutoProfilesWindow(tk.Toplevel):
    def __init__(self, master, biometrics_tab):
        super().__init__(master)
        self.title("Automatic Profiles")
        self.tab = biometrics_tab
        self.vars = {}
        self._build()
        self.refresh()

    def _build(self):
        body = ttk.Frame(self, padding=10)
        body.pack(fill="both", expand=True)
        values = profile_storage.load()
        switches = ttk.LabelFrame(body, text="Switches", padding=6)
        switches.pack(fill="x")
        for key, text in (("enabled", "Automatic profiles on"),
                          ("ask_each", "Ask before creating or saving profiles"),
                          ("strengthen", "Add new matches to existing profiles to make them stronger"),
                          ("by_folder", "Each person has their own folder (links photos, voice, video, ...)"),
                          ("sync_on_unlock", "Check linked folders each time the keyring is unlocked"),
                          ("keep_pictures", "Keep a sealed (encrypted) copy of each photo on its profile (also when enrolling)")):
            self.vars[key] = tk.BooleanVar(value=values[key])
            ttk.Checkbutton(switches, text=text, variable=self.vars[key],
                            command=lambda k=key: self._switch(k)).pack(anchor="w")
        storage = ttk.Frame(body, padding=(0, 6))
        storage.pack(fill="x")
        ttk.Label(storage, text="Stored in:").pack(side="left")
        self.location = ttk.Label(storage, text="")
        self.location.pack(side="left", padx=4)
        ttk.Button(storage, text="Change...", command=self._change_location).pack(side="right")

        folders = ttk.LabelFrame(body, text="Linked folders", padding=6)
        folders.pack(fill="x")
        self.folder_list = tk.Listbox(folders, height=4)
        self.folder_list.pack(fill="x")
        row = ttk.Frame(folders)
        row.pack(fill="x", pady=(4, 0))
        ttk.Button(row, text="Add Folder...", command=self._add_folder).pack(side="left")
        ttk.Button(row, text="Remove", command=self._remove_folder).pack(side="left", padx=4)
        ttk.Button(row, text="Sync Now", command=lambda: run_sync(self, self.tab, on_done=self.refresh)).pack(
            side="left")

        people = ttk.LabelFrame(body, text="Profiles", padding=6)
        people.pack(fill="both", expand=True, pady=(6, 0))
        columns = ("label", "id", "modalities", "where", "storing")
        self.table = ttk.Treeview(people, columns=columns, show="headings", height=10)
        for col, width, title in zip(columns, (140, 90, 220, 80, 70),
                                     ("Profile", "ID", "Biometrics", "Kept in", "Storing")):
            self.table.heading(col, text=title)
            self.table.column(col, width=width, anchor="w")
        self.table.pack(fill="both", expand=True)
        self.table.bind("<Double-1>", lambda _e: self._open_photos())
        row = ttk.Frame(people)
        row.pack(fill="x", pady=(4, 0))
        ttk.Button(row, text="Photos...", command=self._open_photos).pack(side="left")
        ttk.Button(row, text="Storing On/Off", command=self._toggle_storing).pack(side="left", padx=4)
        ttk.Button(row, text="Rename...", command=self._rename).pack(side="left", padx=4)
        ttk.Button(row, text="Delete", command=self._delete).pack(side="left")
        ttk.Button(row, text="Delete All Automatic", command=self._delete_all).pack(side="left", padx=4)
        ttk.Label(body, text="Turning anything off here never deletes anything; profiles stay until you delete "
                             "them.", wraplength=560).pack(anchor="w", pady=(6, 0))

    # ------------------------------------------------------------ data
    def _profiles(self):
        values = profile_storage.load()
        rows = [(r, "automatic") for r in profile_storage.open_store(values).list_records()]
        rows += [(r, "identities") for r in self.tab.main_store().list_records()
                 if auto_profiles.is_auto(r["identity_id"])]
        return values, rows

    def refresh(self):
        values, rows = self._profiles()
        for key, var in self.vars.items():
            var.set(values[key])
        self.location.configure(text=str(profile_storage.location(values)))
        self.folder_list.delete(0, "end")
        for folder in values["folders"]:
            self.folder_list.insert("end", folder)
        self.table.delete(*self.table.get_children())
        for record, where in rows:
            who = record["identity_id"]
            self.table.insert("", "end", iid=f"{where}:{who}", values=(
                record.get("label", who), who, ", ".join(sorted(record.get("templates", {}))) or "-", where,
                "off" if profile_storage.is_paused(values, who) else "on"))

    def _selected(self):
        chosen = self.table.selection()
        if not chosen:
            messagebox.showinfo(APP_TITLE, "Select a profile first.", parent=self)
            return None
        where, who = chosen[0].split(":", 1)
        values = profile_storage.load()
        store = profile_storage.open_store(values) if where == "automatic" else self.tab.main_store()
        return store, who

    # ------------------------------------------------------------ actions
    def _switch(self, key):
        wanted = self.vars[key].get()
        if key == "enabled":
            if wanted and not ask_to_enable(self):
                self.vars[key].set(False)
            elif not wanted:
                disable(self)
        else:
            profile_storage.update(**{key: wanted})
        self.refresh()

    def _change_location(self):
        chosen = filedialog.askdirectory(parent=self, title="Folder for automatic profiles")
        if chosen:
            profile_storage.update(location=chosen)
            messagebox.showinfo(APP_TITLE, "New automatic profiles are stored there from now on. Profiles in the "
                                           "old folder were not moved or deleted.", parent=self)
            self.refresh()

    def _add_folder(self):
        chosen = filedialog.askdirectory(parent=self, title="Folder of photos, recordings and clips")
        if chosen:
            values = profile_storage.load()
            profile_storage.update(folders=values["folders"] + [chosen])
            self.refresh()

    def _remove_folder(self):
        chosen = self.folder_list.curselection()
        if chosen:
            values = profile_storage.load()
            profile_storage.update(folders=[f for i, f in enumerate(values["folders"]) if i != chosen[0]])
            self.refresh()

    def _open_photos(self):
        picked = self._selected()
        if picked:
            store, who = picked
            open_photos(self, self.tab, store, who)

    def _toggle_storing(self):
        picked = self._selected()
        if picked:
            _, who = picked
            paused = not profile_storage.is_paused(profile_storage.load(), who)
            profile_storage.set_paused(who, paused)
            if paused:
                messagebox.showinfo(APP_TITLE, f"Nothing new is stored for {who} from now on. Its profile was not "
                                               "deleted and is still recognised.", parent=self)
            self.refresh()

    def _rename(self):
        picked = self._selected()
        if picked:
            store, who = picked
            prompt = TextPromptDialog(self, "Rename Profile", [("label", "Name", False)])
            if prompt.result and prompt.result["label"].strip():
                record = store.load(who)
                store.save(dict(record, label=prompt.result["label"].strip()))
                self.tab.refresh_list()
                self.refresh()

    def _delete(self):
        picked = self._selected()
        if picked and messagebox.askyesno(APP_TITLE, f"Delete profile {picked[1]} and everything stored for it?",
                                          parent=self):
            picked[0].delete(picked[1])
            profile_storage.set_paused(picked[1], False)
            self.tab.refresh_list()
            self.refresh()

    def _delete_all(self):
        _, rows = self._profiles()
        if not rows:
            messagebox.showinfo(APP_TITLE, "There are no automatic profiles.", parent=self)
            return
        if messagebox.askyesno(APP_TITLE, f"Delete all {len(rows)} automatic profile(s)?", parent=self):
            values = profile_storage.load()
            stores = {"automatic": profile_storage.open_store(values), "identities": self.tab.main_store()}
            for record, where in rows:
                stores[where].delete(record["identity_id"])
            profile_storage.forget_files(profile_storage.update(paused=[]))
            self.tab.refresh_list()
            self.refresh()
