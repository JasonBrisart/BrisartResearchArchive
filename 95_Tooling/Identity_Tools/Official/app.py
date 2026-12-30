"""
File: app.py

Purpose
-------
Tkinter desktop GUI for BrisartIdentityTools: Vault, Biometrics, Packages and
Hardware in one window.

Public interface:
- class App(tk.Tk)
- main()

Design notes:

This module is only the application shell -- the window, the four tabs'
assembly, and the menu bar. It sits at the repository root; everything else
lives in folder-grouped submodules under gui/:

    app.py                <- this file: shell + main() only
    gui/
      core/
        constants.py      APP_TITLE, filetypes, and the repo-root bootstrap
        busy.py           BusyDialog + run_in_background (the threading core)
      widgets/
        dialogs.py        reusable modal dialogs
        path_panel.py     the shared file/folder/drive picker
      tabs/
        tab_vault.py      VaultTab
        tab_biometrics.py BiometricsTab
        tab_packages.py   PackagesTab
        tab_hardware.py   HardwareTab

No cryptography, validation, or persistence logic lives anywhere in gui/ --
every button is wired directly to the same already-tested application layer the
CLIs use.

Importing gui.core.constants first runs the repo-root sys.path bootstrap (it
walks up to version.py) before any tool package is imported by the tab modules.

Supported launch commands, both run from the repository root:
- ``python app.py`` -- runs this file directly.
- ``python cli.py gui`` -- the dispatcher imports this module and calls main().

Communication / relationships
-----------------------------
Depends on (project modules):
- crypto.encryption (crypto/encryption.py) -- the encryption status line
- gui.core.constants (gui/core/constants.py)
- gui.tabs.tab_vault (gui/tabs/tab_vault.py)
- gui.tabs.tab_biometrics (gui/tabs/tab_biometrics.py)
- gui.tabs.tab_packages (gui/tabs/tab_packages.py)
- gui.tabs.tab_hardware (gui/tabs/tab_hardware.py)
- version (version.py)
Standard library: tkinter.
Imported by:
- cli.py (only inside the gui command's handler)
Covered by tests: tests/test_cli_dispatcher.py.

Settings / parameters
---------------------
- ENCRYPTION_WARNING -- text of the start-up pop-up shown when BSR2 is not linked; {problem} is the link's reason, which already says
  to keep 95_Tooling and 97_Encryption together in the same archive folder.

Edge cases
----------
- Without BSR2 the window still opens. A warning pop-up appears
  once at start-up (ENCRYPTION_WARNING with the reason), the status line at
  the bottom and Help > About read "Encryption not found: ...", and any button
  that needs encryption reports the same message through the tab's normal
  error path. The start-up pop-up is an Official extra; LTS-2028 has the
  status line and error dialogs only.
- Otherwise raises nothing and catches nothing of its own.

Known limitations
-----------------
- There is no gui/app.py, so ``python -m gui.app`` is not a launch command.
- Standard-library only (tkinter ships with Python), consistent with the rest
  of this ecosystem's zero-third-party-dependency rule.
- Tests confirm only that the gui command reaches this module's main(); the
  window itself is not exercised, so check visual changes by running it.

Examples
--------
::

    python app.py
"""

import tkinter as tk
from tkinter import messagebox, ttk

# Import core.constants first: this runs the repo-root sys.path bootstrap before
# the tab modules below import vault/biometrics/packages.
from gui.core.constants import APP_TITLE
from crypto import encryption
from gui.tabs.tab_vault import VaultTab
from gui.tabs.tab_biometrics import BiometricsTab
from gui.tabs.tab_packages import PackagesTab
from gui.tabs.tab_hardware import HardwareTab

ENCRYPTION_WARNING = (
    "Encryption isn't working.\n\n{problem}\n\n"
    "The tools will open, but nothing can be encrypted, decrypted, unlocked, "
    "or migrated until this is fixed. Proceed with caution."
)


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("900x640")
        self.minsize(760, 520)
        ttk.Label(
            self, text=encryption.status().describe(), anchor="w", padding=(8, 2)
        ).pack(side="bottom", fill="x")
        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True)
        biometrics_tab = BiometricsTab(notebook)
        vault_tab = VaultTab(notebook, identity_source=biometrics_tab.identity_source)
        biometrics_tab.vault_unlocked = vault_tab.is_unlocked       # saving profiles needs an open vault
        notebook.add(vault_tab, text="Vault")
        notebook.add(biometrics_tab, text="Biometrics")
        notebook.add(PackagesTab(notebook), text="Packages")
        notebook.add(HardwareTab(notebook, identity_source=biometrics_tab.identity_source,
                                 main_store=biometrics_tab.main_store, vault_unlocked=vault_tab.is_unlocked), text="Hardware")
        menu_bar = tk.Menu(self)
        file_menu = tk.Menu(menu_bar, tearoff=False)
        file_menu.add_command(label="Exit", command=self.destroy)
        menu_bar.add_cascade(label="File", menu=file_menu)
        help_menu = tk.Menu(menu_bar, tearoff=False)
        help_menu.add_command(label="About", command=self._show_about)
        menu_bar.add_cascade(label="Help", menu=help_menu)
        self.configure(menu=menu_bar)
        link = encryption.status()
        if not link.available:
            # after(): show it once the main window exists, not before.
            self.after(0, lambda: messagebox.showwarning(
                APP_TITLE, ENCRYPTION_WARNING.format(problem=link.problem), parent=self,
            ))

    def _show_about(self):
        from version import __version__
        messagebox.showinfo(
            APP_TITLE,
            f"BrisartIdentityTools {__version__}\n\n"
            "Local identity tooling: a BSR2-encrypted vault (any file, folder, "
            "or drive, any size), local biometric verification with sealed "
            "templates and file attachments, and identity-bound packages.\n\n"
            "Standard library only. No cloud services, no third-party "
            "dependencies.\n\n"
            f"{encryption.status().describe()}",
        )


def main():
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
