@echo off
REM Purpose:
REM   The one entry point for BCC Studio, and the only thing a person runs. Double-click it after
REM   any change: an update zip waiting in .bcc-updates\, an edit, or nothing. It applies the
REM   updates, puts every source file in the layout bcc fmt gives it, rebuilds the compiler and
REM   requires it to rebuild itself to the same bytes, runs the whole verification suite, checks
REM   that Studio compiles, records the tree as verified, and starts Studio. A tree that has not
REM   changed since it last passed starts Studio at once. seed\bcc.exe is only ever run by this
REM   file, so nobody has to type one of its commands.
REM
REM Communication / relationships:
REM   Runs seed\bcc.exe, or build\next.exe when the seed is of another release, for version, fmt,
REM   reseal, record, verify, check, and studio --detach. BCC owns everything that is BCC's: the
REM   layout, the rebuild, the fixed-point comparison, sealing and promoting the seed, the tests,
REM   and compiling Studio. This file owns only what Windows must do before BCC can run: opening
REM   an update zip (tar.exe), checking its hash (certutil), finding a compiler to start from,
REM   and starting Studio. tests\structure.bcc holds that this is the one file at the root that
REM   is not BCC, that it never reaches the network, and that the file types it lets an update
REM   bring are the ones the structure test allows.
REM
REM Settings / parameters:
REM   No arguments are accepted; every run uses the same fail-closed workflow. An update is a zip
REM   with a .sha256 beside it (NAME.zip and NAME.zip.sha256, which holds the SHA-256 of the zip),
REM   put in .bcc-updates\. If the source-state digest equals the digest recorded after the last
REM   complete successful run and seed\bcc.exe matches its seal and release, Studio opens at
REM   once through `bcc studio --detach` and no test runs. Otherwise the whole pipeline is
REM   mandatory, and a failed step stops everything after it.
REM
REM Edge cases:
REM   Updates. Zips are applied oldest first. An update is refused whole, moved to
REM   .bcc-updates\refused\, and nothing is changed when its .sha256 is missing or does not match,
REM   when it holds anything but BCC source and test data (.bcc .bccdoc .bccv .seal .expected
REM   .exit .args .input .bccpkg), when a name has two dots, a colon, a short 8.3 form, a .bcc-
REM   folder, a quote, or a character cmd.exe treats as its own (! % ^ & ( ) * ? < > |), when a
REM   part of a name is one Windows keeps for a device (con, prn, aux, nul, com1 to com9, lpt1
REM   to lpt9, with or without an ending), when anything is outside the known
REM   folders (compiler, docs, examples, programs, runtime, tests, tools, with cli.bcc and
REM   version.bcc), when it is over 64 MiB or 5000 entries, when its entries say they hold more
REM   than 128 MiB once unpacked, or when its release is older than the one installed. seed\,
REM   build\, and this file are never in an update. Every file an
REM   update replaces is first copied to the run folder in build\output\runs (before-update-N),
REM   and an applied zip is kept in .bcc-updates\applied\.
REM   Run record. Every run writes run-record.txt in its run folder under build\output\runs: when
REM   it started, who ran it on which machine and Windows, whether the folder is synced by
REM   OneDrive, the ledger folders and how many files each holds (at the start, at the end or
REM   after a stop), when each of the 13 steps began, the digest of the seed before and after the
REM   reseal, the updates it applied and each file they added or replaced, each file it put in
REM   layout, each file it took out as no longer part of BCC, every bcc command it ran, how many
REM   steps of verify passed and failed with the failed steps and what BCC printed on its error
REM   channel, every folder it made, and that it used no network. It is for the person; nothing reads it back.
REM   .bcc-updates\applied\applied.txt keeps one line for each update ever applied, with the
REM   releases, the counts, and the SHA-256. bcc ledger summary has what BCC itself ran and
REM   made, and bcc audit says what a program built with it can do.
REM   A failed verify prints, under each test that failed, the claims of it that failed (the
REM   CHECK FAIL lines of build\NAME-tests.err, and the DETAIL lines of build\NAME-tests.out, in which
REM   a claim says what it found, such as the name of a file that is out of place), and, for a document example that failed in this
REM   run and printed something other than its prints rows say, what it printed and what the
REM   document says (an example left by an earlier run is not shown), and what BCC printed on
REM   its error channel (build\verify-errors.txt), so the reason is on the screen and in the
REM   console, and the full run folder is kept. The EVENT lines the tests wrote with note
REM   (build\verify-events.txt) are shown after every verify and are in the run record, so a test
REM   that needed another try says so even when verify passed.
REM   Repair. Every .bcc and .bccdoc file is put through bcc fmt, which tests\structure.bcc
REM   requires, except the fixtures of tests\commands, tests\programs, and tests\fixtures, which
REM   are written as they are on purpose. A file bcc fmt cannot read stops the run.
REM   Computer. The first thing printed, before any step, is which Windows this is (what ver
REM   says) and which processor, and that BCC supports Windows on ARM64 only. On anything else
REM   it prints a notice that says BCC might not work there, that other operating systems and
REM   processors are not supported and have no date, that anyone who wants to follow development
REM   builds should get a Windows on ARM64 laptop, and that running under Wine or an emulator has
REM   not been tested, and it waits for a key: the run goes on if the person chooses, and nothing
REM   here refuses a computer. The run record says which it was.
REM   Ledgers of other releases. At step 13, when every compiler that ran is this release's, every
REM   .bcc-ledger- folder of another release is moved whole to build\output\ledgers, since BCC
REM   never reads one again; one that cannot be moved is left in place and said so. A run that
REM   stops before step 13 moves none.
REM   Launcher release. LAUNCHER_RELEASE is the release this file was written for. An update zip
REM   never carries the launcher, so it is copied by hand with each release; tests\structure.bcc
REM   holds the number equal to version.bcc's, and step 3 stops at once, naming both releases, when
REM   the source tree is of a later release than the launcher.
REM   Seed trust. The seed is the first program of the whole chain, so it is hashed before it is run
REM   once: its SHA-256 must be the one in seed\bcc.exe.seal, and one BCC recorded in
REM   build\cache\seed-history.txt, which BCC appends to each time it seals a seed (the first run
REM   that finds no history records the seed it finds). A seed that fails either is not run, and the
REM   run stops with both digests on the screen. With BCC_SEED_ANCHOR naming a file outside the
REM   BCC folder, the seed must also be in that file, and each new seed is appended to it, so a
REM   seed and a seal that were both replaced from inside the folder are still refused.
REM   Seed recovery. A missing seed is recovered from a versioned root compiler, build\stage2.exe,
REM   build\stage3.exe, a preserved compiler artifact, the Windows Recycle Bin, or Downloads, and
REM   only a file whose SHA-256 is the sealed one or one in the history or the anchor is used: a
REM   file that merely runs is not. A recovered seed forces the whole pipeline.
REM   Seed release. A seed of another release builds build\next.exe from cli.bcc, and that
REM   compiler does the repair and the reseal; a seed that cannot build this source means a
REM   release was skipped, and the updates between must be applied first.
REM   Strict updates. With BCC_STRICT_UPDATES=yes the SHA-256 of each update is typed or pasted at a
REM   prompt, from a place the person trusts, and the .sha256 beside the zip is not read, so a zip
REM   and a hash that were both put in .bcc-updates are still refused.
REM   State. The source-state digest covers the BCC source files and this file, and leaves out
REM   build\, seed\, .git\, PROJECT_CONTEXT_EXPORTS\, and every folder named .bcc-, so using
REM   Studio does not make the tests run again. A parity program in tests\programs with no
REM   .expected file is recorded once before verify and never replaces one that exists. The
REM   files of the Registry library, which release 1.206.0 took out of BCC
REM   (runtime\library\registry.bcc and tests\registrykeys.bcc), are taken out before anything is
REM   built, since an update adds and replaces files and never deletes one.
REM   After Studio starts, the window stays open until a key is pressed.
REM   Line endings. Every line of this file ends with CR LF, because cmd.exe finds a label and comes
REM   back from a call by byte position, and in a file whose lines end with a bare line feed (one
REM   that Git, an editor, or a copy rewrote) it loses its place: steps are skipped, a failure
REM   returns to an earlier line, and a value that a skipped step would have read is empty. Before
REM   it does anything else this file reads itself, and when it finds a line that does not end
REM   with CR LF it rewrites itself with Windows line endings, says so, and stops, all in one
REM   block that cmd.exe has already read, so no run goes on in a file it cannot follow. The next
REM   double-click is the first run of the repaired file.
REM   Guides. Right after step 3, every .docx in docs\ (such as the beginner's guide) has each
REM   1.X.Y release number in its text brought to the release of the source tree, so a guide never
REM   names an older release than the one it ships with. The guide is changed in a copy and put in
REM   place only when the copy was written whole; the file as it was goes to the run folder, and a
REM   guide that cannot be changed is said so and the run goes on.
REM
REM Known limitations:
REM   The .sha256 finds a damaged or swapped zip and not a forged pair: whoever can write
REM   .bcc-updates\ can write both. A device name is refused as it is written: a name that spells
REM   one with a character Windows reads as a letter of it (COM and LPT with a superscript digit)
REM   is not found by this test. The unpacked size is the one the zip says each entry has: a
REM   zip that understates it is stopped only by the check of what came out and by the disk.
REM   Applying an update does not roll back when a later step fails; the replaced files
REM   are in the run folder and the update stays applied. The digest uses Windows PowerShell 5.1
REM   and SHA-256. Files held open by a running Studio cannot be preserved until it closes. BCC
REM   produces Windows ARM64 executables and runs only on Windows on ARM64. The ledgers moved to
REM   build\output\ledgers and the run folders are never deleted, so they grow with every run
REM   until a person removes them. `bcc verify` builds a new test executable in build\ for
REM   every tests\*.bcc file, so with Controlled folder access on, tests that write files fail
REM   until the BCC folder is out of a protected folder (Documents) or the protection is off.
REM   The guide update reads each release number inside one run of text, so a number that an edit
REM   in Word split across two runs is left as it was, and a guide that is open in Word cannot be
REM   replaced and is left as it was. Whether the file read by the line-ending check is the one
REM   being run is not checked when the launcher is started through a link to it.
REM
REM Examples:
REM   Double-click BCC Studio.bat
REM   Put BCC_1.188.0_update.zip and BCC_1.188.0_update.zip.sha256 in .bcc-updates\, then
REM   double-click BCC Studio.bat

setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0"
title BCC Studio

REM ================================================================
REM Line endings
REM ================================================================
REM cmd.exe finds a label, and comes back from a call, by byte position in this file. In a file
REM whose lines end with a bare line feed it loses its place, so this file reads itself before it
REM does anything else. A line that does not end with CR LF is put right in one block, which
REM cmd.exe has already read whole, and the run stops: it must not go on in a file it cannot
REM follow. Nothing before this block calls a label or jumps to one.

set "LAUNCHER_FILE=%~f0"
set "LAUNCHER_LF=0"

powershell.exe -NoProfile -Command "if ([IO.File]::ReadAllText($env:LAUNCHER_FILE) -match '(?<!\r)\n') { exit 7 } else { exit 0 }" >nul 2>&1

set "LAUNCHER_LF=%ERRORLEVEL%"

if "%LAUNCHER_LF%"=="7" (
    echo.
    echo [FAILED] BCC Studio.bat has lines that end with a bare line feed, and cmd.exe cannot
    echo          follow such a file: it skips steps and returns to the wrong line.
    echo          This is what Git, an editor, or a copy does when it rewrites line endings.
    echo.
    echo [..] Rewriting BCC Studio.bat with Windows line endings.
    powershell.exe -NoProfile -Command "$p=$env:LAUNCHER_FILE; $t=[IO.File]::ReadAllText($p); $t=$t -replace '\r?\n',[Environment]::NewLine; [IO.File]::WriteAllText($p,$t,(New-Object Text.UTF8Encoding $false))" >nul 2>&1
    echo [OK] Done. Nothing else was run. Start BCC Studio.bat again.
    echo.
    echo      To keep Git from changing it back, put this line in the .gitattributes at the top
    echo      of the repository: BCC?Studio.bat text eol=crlf
    echo.
    pause
    exit /b 1
)

REM ================================================================
REM Configuration
REM ================================================================

set "SEED=seed\bcc.exe"
set "SEAL=seed\bcc.exe.seal"
set "SEED_HISTORY=build\cache\seed-history.txt"
set "LAUNCHER_RELEASE=1.216.0"
set "STUDIO_SOURCE=tools\studio.bcc"
set "STUDIO_DIRECTORY=build\cache"
set "STUDIO_EXE=build\cache\studio.exe"
set "OUTPUT_ROOT=build\output\runs"
set "VALIDATED_STATE=build\cache\validated-tree.sha256"

set "RUN_ID="
set "RUN_OUTPUT="
set "RUN_RECORD="
set "WANTED="
set "HAVE="
set "SEALED="
set "ACTUAL="
set "CURRENT_STATE="
set "PREVIOUS_STATE="
set "FOUND="

echo ================================================================
echo                           BCC STUDIO
echo ================================================================
echo.
echo BCC folder:
echo   %CD%
echo.

REM The first thing a person is told: which Windows and which processor this is, and that BCC
REM supports Windows on ARM64 only. On anything else the notice says so plainly and waits for a
REM key, and the run goes on if the person chooses to try: nothing here refuses a computer.
call :SHOW_COMPUTER

REM ================================================================
REM Step 1: BCC folder
REM ================================================================

echo [1/13] Checking the BCC folder...
echo.

for %%F in (cli.bcc version.bcc tools\studio.bcc) do (
    if not exist "%%F" (
        echo [FAILED] %%F is missing.
        echo          This launcher must be in the BCC folder.
        goto FAIL_BEFORE_OUTPUT
    )
)

if not exist "seed" (
    mkdir "seed"
    if errorlevel 1 (
        echo [FAILED] Could not create the seed directory.
        goto FAIL_BEFORE_OUTPUT
    )
)

if not exist "build" (
    mkdir "build"
    if errorlevel 1 (
        echo [FAILED] Could not create the build directory.
        goto FAIL_BEFORE_OUTPUT
    )
)

if not exist "%STUDIO_DIRECTORY%" (
    mkdir "%STUDIO_DIRECTORY%"
    if errorlevel 1 (
        echo [FAILED] Could not create %STUDIO_DIRECTORY%.
        goto FAIL_BEFORE_OUTPUT
    )
)

if not exist "build\output" (
    mkdir "build\output"
    if errorlevel 1 (
        echo [FAILED] Could not create build\output.
        goto FAIL_BEFORE_OUTPUT
    )
)

if not exist "%OUTPUT_ROOT%" (
    mkdir "%OUTPUT_ROOT%"
    if errorlevel 1 (
        echo [FAILED] Could not create %OUTPUT_ROOT%.
        goto FAIL_BEFORE_OUTPUT
    )
)

echo [OK] BCC folder found.
echo.

REM Files that are no longer part of BCC are taken out in step 2, after any update, so that
REM what is taken out is in the run record.

REM ================================================================
REM Create this run's artifact directory
REM ================================================================

for /f "usebackq delims=" %%T in (`powershell.exe -NoProfile -Command "Get-Date -Format 'yyyyMMdd-HHmmss-fff'"`) do (
    if not defined RUN_ID set "RUN_ID=%%T"
)

if not defined RUN_ID (
    set "RUN_ID=run-%RANDOM%-%RANDOM%"
)

set "RUN_OUTPUT=%OUTPUT_ROOT%\%RUN_ID%"

mkdir "%RUN_OUTPUT%" >nul 2>&1

if errorlevel 1 (
    echo [FAILED] Could not create:
    echo          %RUN_OUTPUT%
    goto FAIL_BEFORE_OUTPUT
)

REM The run record: one text file in the run folder that says what this run did, in the order
REM it did it: the updates it applied and each file they added or replaced, the files it
REM put in layout, the commands it ran, the folders it made, and that it used no network.
REM Nothing reads it back; it is for the person, and bcc ledger summary has the rest.
set "RUN_RECORD=%RUN_OUTPUT%\run-record.txt"

> "%RUN_RECORD%" echo BCC RUN RECORD
>> "%RUN_RECORD%" echo started %DATE% %TIME%
>> "%RUN_RECORD%" echo folder %CD%
>> "%RUN_RECORD%" echo file BCC Studio.bat
>> "%RUN_RECORD%" echo network none: this launcher names no network program, and tests\structure.bcc holds that
>> "%RUN_RECORD%" echo folders it may make: seed build build\cache build\output build\output\runs build\output\ledgers .bcc-updates .bcc-updates\applied .bcc-updates\refused build\update-work, and this run's folder
>> "%RUN_RECORD%" echo folder made %RUN_OUTPUT%

call :NOTE "user %USERNAME% on %COMPUTERNAME%, processor %PROCESSOR_ARCHITECTURE%"

if "%COMPUTER_SUPPORTED%"=="yes" call :NOTE "this is Windows on ARM64, which BCC supports"

if not "%COMPUTER_SUPPORTED%"=="yes" call :NOTE "this is NOT Windows on ARM64, which is all BCC supports: the person was told and went on"

for /f "delims=" %%V in ('ver') do call :NOTE "%%V"

echo %CD%| findstr /i /c:"\OneDrive" >nul 2>&1

if not errorlevel 1 call :NOTE "the BCC folder is inside a folder that OneDrive syncs: OneDrive can hold a file for a moment while it syncs it, and BCC waits that out for the ledger"

call :NOTE_LEDGER "at the start"

echo Artifact destination:
echo   %RUN_OUTPUT%
echo Run record:
echo   %RUN_RECORD%
echo.

REM ================================================================
REM Preserve artifacts left by the previous Studio session
REM ================================================================

echo [..] Preserving files left by the previous run.
echo.

call :ORGANIZE_BUILD

if errorlevel 1 (
    goto FAIL_NO_ORGANIZE
)

echo.

REM ================================================================
REM Step 2: Apply the updates waiting in .bcc-updates
REM ================================================================

echo [2/13] Looking for updates in .bcc-updates...
call :NOTE "step 2 of 13: Looking for updates in .bcc-updates... began %TIME%"
echo.

call :APPLY_UPDATES

if errorlevel 1 goto FAIL

REM An update adds and replaces files and never deletes one, so what is no longer part of BCC
REM is taken out again after it.
call :REMOVE_OBSOLETE

if errorlevel 1 goto FAIL

REM ================================================================
REM Step 3: Read desired release
REM ================================================================

echo [3/13] Reading the BCC release...
call :NOTE "step 3 of 13: Reading the BCC release... began %TIME%"
echo.

for /f tokens^=2^ delims^=^" %%V in ('findstr /c:"give " version.bcc') do (
    if not defined WANTED set "WANTED=%%V"
)

if not defined WANTED (
    echo [FAILED] Could not read the release from version.bcc.
    goto FAIL
)

echo [OK] This source tree is BCC release %WANTED%.
echo.

REM This launcher was written for the release in LAUNCHER_RELEASE, and tests\structure.bcc holds
REM that number equal to the one in version.bcc, so every release ships its launcher with it. An
REM update zip cannot carry the launcher, which is what applies and checks updates, so it is copied
REM by hand. A source tree of a later release than this launcher is refused here, in a second, and
REM not found twenty minutes later by the structure test of bcc verify.
call :VERSION_ORDER "%LAUNCHER_RELEASE%" "%WANTED%"

if "%VERSION_SMALLER%"=="1" (
    echo [FAILED] BCC Studio.bat is older than the source tree it was started on.
    echo          This launcher was written for release %LAUNCHER_RELEASE%.
    echo          The source tree is release %WANTED%.
    echo          An update zip never carries the launcher. Copy BCC Studio.bat from the %WANTED%
    echo          update over this file and start it again: the update is already applied.
    goto FAIL
)

call :NOTE "launcher release %LAUNCHER_RELEASE%, source release %WANTED%"

call :SYNC_GUIDE

REM ================================================================
REM Step 4: Find or recover a bootstrap compiler
REM ================================================================

echo [4/13] Finding a bootstrap BCC compiler...
call :NOTE "step 4 of 13: Finding a bootstrap BCC compiler... began %TIME%"
echo.

if exist "%SEED%" goto HAVE_SEED

REM A compiler is used as the seed only when its SHA-256 is one BCC vouches for: the one in
REM seed\bcc.exe.seal, one in the seed history (build\cache\seed-history.txt, which BCC writes
REM each time it seals a seed), or one in the external anchor (BCC_SEED_ANCHOR). A file that only
REM has the right name is not used, since the seed is the first program of the whole chain.
call :READ_SEAL

REM Prefer the newest versioned compiler in the BCC folder.
for /f "delims=" %%F in ('dir /b /a-d /o-d "bcc_*.exe" 2^>nul') do call :TRY_CANDIDATE "%%F"

REM Prefer permanent self-hosting fixed-point executables, then older build layouts.
call :TRY_CANDIDATE "build\stage2.exe"
call :TRY_CANDIDATE "build\stage3.exe"
call :TRY_CANDIDATE "build\previous-seed.exe"
call :TRY_CANDIDATE "build\reseal-stage2.exe"
call :TRY_CANDIDATE "build\reseal-stage3.exe"
call :TRY_CANDIDATE "build\next.exe"

REM Search prior preserved output runs.
for /f "delims=" %%F in ('dir /s /b /a-d /o-d "%OUTPUT_ROOT%\*\previous-seed.exe" 2^>nul') do call :TRY_CANDIDATE "%%F"
for /f "delims=" %%F in ('dir /s /b /a-d /o-d "%OUTPUT_ROOT%\*\reseal-stage2.exe" 2^>nul') do call :TRY_CANDIDATE "%%F"
for /f "delims=" %%F in ('dir /s /b /a-d /o-d "%OUTPUT_ROOT%\*\reseal-stage3.exe" 2^>nul') do call :TRY_CANDIDATE "%%F"
for /f "delims=" %%F in ('dir /s /b /a-d /o-d "%OUTPUT_ROOT%\*\next.exe" 2^>nul') do call :TRY_CANDIDATE "%%F"

REM Last resort: a seed that was deleted is usually still in the Windows Recycle Bin, and an
REM older BCC download may hold one. Only a copy whose SHA-256 is the one in seed\bcc.exe.seal
REM is used: a file that merely runs is not, since it would be the first program of the chain.
if not defined FOUND (
    echo [..] Looking for a BCC compiler in the Recycle Bin and in Downloads...
    for /f "usebackq delims=" %%F in (`powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "$s=(Get-Content -LiteralPath 'seed\bcc.exe.seal' -Raw -ErrorAction SilentlyContinue); $want=''; if($s){$want=(($s.Trim() -split '\s+')[-1]).ToLower()}; $names=@('bcc.exe','stage2.exe','stage3.exe','previous-seed.exe','next.exe','reseal-stage2.exe','reseal-stage3.exe'); $c=@(); try{ $bin=(New-Object -ComObject Shell.Application).Namespace(10); foreach($i in $bin.Items()){ if($names -contains $i.Name){ $c+=[IO.FileInfo]$i.Path } } }catch{}; $dl=Join-Path $env:USERPROFILE 'Downloads'; if(Test-Path $dl){ foreach($f in (Get-ChildItem -LiteralPath $dl -Recurse -File -ErrorAction SilentlyContinue)){ if(($names -contains $f.Name) -or ($f.Name -like 'bcc_*.exe')){ $c+=$f } } }; $arr=[object[]]$c; $keys=[long[]]@(foreach($f in $arr){ $f.LastWriteTime.Ticks }); if($arr.Count -gt 1){ [Array]::Sort($keys,$arr); [Array]::Reverse($arr) }; $c=$arr; $pick=$null; foreach($f in $c){ if(-not $pick -and $f.Exists -and (Get-FileHash -LiteralPath $f.FullName -Algorithm SHA256).Hash.ToLower() -eq $want){ $pick=$f } }; if($pick){ $pick.FullName }"`) do (
        if not defined FOUND set "FOUND=%%F"
    )
)

if not defined FOUND (
    echo [FAILED] No bootstrap BCC compiler was found.
    echo.
    echo Searched:
    echo   seed\bcc.exe
    echo   bcc_*.exe in the BCC folder
    echo   build\stage2.exe
    echo   build\stage3.exe
    echo   legacy build compiler artifacts
    echo   preserved compiler artifacts under %OUTPUT_ROOT%
    echo   the Windows Recycle Bin and the Downloads folder
    echo   A file is used only when its SHA-256 is the sealed one or one BCC recorded.
    echo.
    echo seed\bcc.exe is the compiler that builds BCC; it is never in an update zip.
    echo Restore it from the OneDrive recycle bin at onedrive.com, put it in seed\,
    echo and run this launcher again. Never delete seed\ or build\ when updating.
    goto FAIL
)

echo [..] Recovering the seed from:
echo      %FOUND%
echo.

copy /y "%FOUND%" "%SEED%" >nul

if errorlevel 1 (
    echo [FAILED] Could not copy:
    echo          %FOUND%
    echo          to %SEED%
    goto FAIL
)

if not exist "%SEED%" (
    echo [FAILED] The copy reported success, but %SEED% does not exist.
    goto FAIL
)

REM The recovered seed is recorded, and always forces the complete pipeline.
call :HASH_FILE "%SEED%"
set "ACTUAL=%HASHED%"
call :RECORD_SEED "recovered"
goto FULL_PIPELINE

REM ================================================================
REM Step 5: Validate existing seed and calculate source state
REM ================================================================

:HAVE_SEED

REM The seed is hashed and checked against its seal and the seed history before it is run once:
REM it is the first program of the chain, and a compiler of another release used to be run
REM before its seal was looked at.
call :SEED_TRUST

if errorlevel 1 goto FAIL

echo [5/13] Checking the installed compiler and validated state...
call :NOTE "step 5 of 13: Checking the installed compiler and validated state... began %TIME%"
echo.

for /f "delims=" %%V in ('"%SEED%" version 2^>nul') do (
    if not defined HAVE set "HAVE=%%V"
)

if not defined HAVE (
    echo [..] seed\bcc.exe exists but does not execute.
    echo      BCC supports Windows on ARM64 only. On any other computer this is expected.
    echo      The complete pipeline cannot continue with this seed.
    goto FAIL
)

echo [OK] seed\bcc.exe runs.
echo      Seed release: %HAVE%
echo      Tree release: %WANTED%
echo.

REM A release mismatch forces the complete pipeline.
if not "%HAVE%"=="%WANTED%" (
    echo [..] The seed and source tree are different releases.
    goto FULL_PIPELINE
)

REM A missing seal forces the complete pipeline.
if not exist "%SEAL%" (
    echo [..] seed\bcc.exe.seal is missing.
    goto FULL_PIPELINE
)

for /f "usebackq tokens=3" %%S in ("%SEAL%") do (
    if not defined SEALED set "SEALED=%%S"
)

if not defined SEALED (
    echo [..] The seed seal could not be read.
    goto FULL_PIPELINE
)

for /f "skip=1 delims=" %%H in ('certutil -hashfile "%SEED%" SHA256 ^| findstr /v /i "certutil"') do (
    if not defined ACTUAL set "ACTUAL=%%H"
)

if defined ACTUAL set "ACTUAL=%ACTUAL: =%"

if not defined ACTUAL (
    echo [..] The seed SHA-256 could not be calculated.
    goto FULL_PIPELINE
)

if /I not "%SEALED%"=="%ACTUAL%" (
    echo [..] seed\bcc.exe does not match its seal.
    goto FULL_PIPELINE
)

REM A missing successful validation state forces the complete pipeline.
if not exist "%VALIDATED_STATE%" (
    echo [..] No successful validated-tree record exists.
    goto FULL_PIPELINE
)

call :CALCULATE_TREE_STATE

if errorlevel 1 (
    echo [..] The current BCC source state could not be calculated.
    goto FULL_PIPELINE
)

set /p PREVIOUS_STATE=<"%VALIDATED_STATE%"

if not defined PREVIOUS_STATE (
    echo [..] The validated-tree record is empty.
    goto FULL_PIPELINE
)

if /I not "%CURRENT_STATE%"=="%PREVIOUS_STATE%" (
    echo [..] BCC source or launcher content changed after the last successful verification.
    goto FULL_PIPELINE
)

echo [OK] The compiler is current and matches its seal.
echo [OK] The complete current source state previously passed verification.
echo [..] Studio is compiled when it opens, if it changed since it was last compiled.
echo.
echo Nothing requires rebuilding, so the tests are not run again.
echo.

goto LAUNCH_STUDIO

REM ================================================================
REM Complete mandatory pipeline
REM ================================================================

:FULL_PIPELINE

echo.
echo ================================================================
echo                  COMPLETE BCC PIPELINE REQUIRED
echo ================================================================
echo.
echo A compiler, source, seal, Studio, or validation-state difference
echo was detected. Every stage below is mandatory.
echo.

REM Delete the prior successful-state marker before starting.
REM It will be recreated only after every required stage passes.
if exist "%VALIDATED_STATE%" (
    del /q "%VALIDATED_STATE%" >nul 2>&1

    if exist "%VALIDATED_STATE%" (
        echo [FAILED] Could not invalidate the previous validation record.
        goto FAIL
    )
)

REM ================================================================
REM Step 6: A compiler of this release
REM ================================================================

set "HAVE="

for /f "delims=" %%V in ('"%SEED%" version 2^>nul') do (
    if not defined HAVE set "HAVE=%%V"
)

if not defined HAVE (
    echo [FAILED] The bootstrap compiler does not execute.
    echo          BCC supports Windows on ARM64 only. On any other computer this is expected.
    goto FAIL
)

call :NOTE_SEED_DIGEST "before this run"

set "TREE_COMPILER=%SEED%"

if "%HAVE%"=="%WANTED%" (
    echo [6/13] The seed is release %WANTED%, so it is the compiler of this release.
    call :NOTE "step 6 of 13: The seed is release %WANTED%, so it is the compiler of this release. began %TIME%"
    echo.
) else (
    echo [6/13] Building a compiler of release %WANTED% with the seed, release %HAVE%...
    call :NOTE "step 6 of 13: Building a compiler of release %WANTED% with the seed, release %HAVE%... began %TIME%"
    echo.

    call :BUILD_INTERMEDIATE

    if errorlevel 1 goto FAIL

    set "TREE_COMPILER=build\next.exe"
)

REM ================================================================
REM Step 7: Put every source file in the layout bcc fmt gives it
REM ================================================================

echo [7/13] Putting every source file and document in the layout bcc fmt gives it...
call :NOTE "step 7 of 13: Putting every source file and document in the layout bcc fmt gives it... began %TIME%"
echo.

call :NOTE "ran %TREE_COMPILER% fmt over every .bcc and .bccdoc file of the folder"

call :REPAIR_LAYOUT "%TREE_COMPILER%"

if errorlevel 1 goto FAIL

REM ================================================================
REM Step 8: Rebuild and reseal the compiler
REM ================================================================

echo [8/13] Rebuilding and resealing the BCC compiler...
call :NOTE "step 8 of 13: Rebuilding and resealing the BCC compiler... began %TIME%"
echo.

if "%TREE_COMPILER%"=="%SEED%" (
    echo [..] Running seed\bcc.exe reseal.
    echo      BCC must build Stage 2 and Stage 3 and require identical bytes.
    echo.

    call :NOTE "ran %SEED% reseal"

    "%SEED%" reseal

    if not errorlevel 1 goto COMPILER_REBUILT

    echo.
    echo [..] Direct reseal failed.
    echo      Building an intermediate compiler from this source tree.
    echo.

    call :BUILD_INTERMEDIATE

    if errorlevel 1 goto FAIL
)

echo [..] Running build\next.exe reseal.
echo.

call :NOTE "ran build\next.exe reseal"

"build\next.exe" reseal

if errorlevel 1 (
    echo [FAILED] build\next.exe could not complete reseal.
    echo          The BCC reseal failure is shown above.
    goto FAIL
)

REM ================================================================
REM Confirm rebuilt compiler and seal
REM ================================================================

:COMPILER_REBUILT

set "HAVE="
set "SEALED="
set "ACTUAL="

for /f "delims=" %%V in ('"%SEED%" version 2^>nul') do (
    if not defined HAVE set "HAVE=%%V"
)

if not defined HAVE (
    echo [FAILED] The rebuilt seed does not execute.
    goto FAIL
)

if not "%HAVE%"=="%WANTED%" (
    echo [FAILED] The rebuilt seed reports release "%HAVE%".
    echo          Expected release "%WANTED%".
    goto FAIL
)

if not exist "%SEAL%" (
    echo [FAILED] The compiler was rebuilt, but %SEAL% was not created.
    goto FAIL
)

for /f "usebackq tokens=3" %%S in ("%SEAL%") do (
    if not defined SEALED set "SEALED=%%S"
)

for /f "skip=1 delims=" %%H in ('certutil -hashfile "%SEED%" SHA256 ^| findstr /v /i "certutil"') do (
    if not defined ACTUAL set "ACTUAL=%%H"
)

if defined ACTUAL set "ACTUAL=%ACTUAL: =%"

if not defined SEALED (
    echo [FAILED] The rebuilt seed seal could not be read.
    goto FAIL
)

if not defined ACTUAL (
    echo [FAILED] The rebuilt seed SHA-256 could not be calculated.
    goto FAIL
)

if /I not "%SEALED%"=="%ACTUAL%" (
    echo [FAILED] The rebuilt seed does not match its seal.
    goto FAIL
)

call :RECORD_SEED "resealed to %WANTED%"
call :NOTE "the seed is release %WANTED%, built twice to the same bytes, and sealed"
call :NOTE_SEED_DIGEST "after the reseal"

echo [OK] seed\bcc.exe is release %WANTED%.
echo [OK] The compiler rebuilt itself to a fixed point.
echo [OK] The promoted seed matches its seal.
echo.

REM ================================================================
REM Step 9: Mandatory complete verification
REM ================================================================

echo [9/13] Running the mandatory complete BCC verification suite...
call :NOTE "step 9 of 13: Running the mandatory complete BCC verification suite... began %TIME%"
echo.

REM A parity program in tests\programs with no .expected file yet has its output recorded
REM once, by the compiler just rebuilt; bcc record never replaces an .expected file that
REM exists, so a recorded baseline is only ever written for a program that has none.
set "MISSING_EXPECTED="

for %%P in (tests\programs\*.bcc) do (
    if not exist "tests\programs\%%~nP.expected" set "MISSING_EXPECTED=1"
)

if defined MISSING_EXPECTED (
    echo [..] Recording the output of parity programs that have none yet.
    call :NOTE "ran %SEED% record tests\programs, which writes an .expected file only for a program that has none"
    "%SEED%" record tests\programs

    if errorlevel 1 (
        echo [FAILED] bcc record could not record every parity program.
        goto FAIL
    )

    echo.
)

call :NOTE "ran %SEED% verify, which builds and runs every test in build"

REM BCC's error channel goes to a file for the run and is shown after verify: the messages that
REM end a process, such as the ledger that could not be written, are printed there and are not
REM among the steps. It is kept in the run folder with the rest.
"%SEED%" verify 2> "build\verify-errors.txt"

set "VERIFY_FAILED="
if errorlevel 1 set "VERIFY_FAILED=1"

call :VERIFY_RECORD

if defined VERIFY_FAILED (
    echo.
    echo [FAILED] The complete BCC verification suite failed.
    echo          Every FAIL line above identifies a required failed step.
    echo          Each test's own output is build\NAME-tests.out, kept in the run folder below.
    echo          Every step and every test, failures first, as one document: build\verify-report.bccdoc
    echo          Studio will not be rebuilt or opened.
    call :SUMMARIZE_TESTS
    goto FAIL
)

call :NOTE "verify passed; what it proved is in build\verify-report.bccdoc, kept in this folder"

echo.
echo [OK] The complete BCC verification suite passed.
echo      What it proved, step by step and test by test: build\verify-report.bccdoc
echo.

REM ================================================================
REM Step 10: Build Studio
REM ================================================================

echo [10/13] Building BCC Studio...
call :NOTE "step 10 of 13: Building BCC Studio... began %TIME%"
echo.

if not exist "%STUDIO_DIRECTORY%" (
    mkdir "%STUDIO_DIRECTORY%"

    if errorlevel 1 (
        echo [FAILED] Could not create %STUDIO_DIRECTORY%.
        goto FAIL
    )
)

REM `bcc studio` owns building Studio: it compiles tools\studio.bcc into build\cache\studio.exe
REM only when the source changed, and starts it with BCC_COMPILER set so Run and Build use this
REM compiler. Building it here as a plain program skipped that, and running the result with an
REM argument opened a Studio window that the launcher then waited on.
call :NOTE "ran %SEED% check %STUDIO_SOURCE%"

"%SEED%" check "%STUDIO_SOURCE%"

if errorlevel 1 (
    echo [FAILED] BCC could not compile %STUDIO_SOURCE%.
    echo          The compiler error is shown above.
    goto FAIL
)

echo [OK] BCC Studio compiles; bcc studio builds and caches it when it starts.
echo.

REM ================================================================
REM Step 11: Preserve generated artifacts
REM ================================================================

echo [11/13] Preserving generated artifacts...
call :NOTE "step 11 of 13: Preserving generated artifacts... began %TIME%"
echo.

call :ORGANIZE_BUILD

if errorlevel 1 (
    goto FAIL_NO_ORGANIZE
)

echo.
echo [OK] Generated top-level artifacts were preserved.
echo.

REM ================================================================
REM Step 12: Record successfully validated source state
REM ================================================================

echo [12/13] Recording the successfully validated source state...
call :NOTE "step 12 of 13: Recording the successfully validated source state... began %TIME%"
echo.

call :CALCULATE_TREE_STATE

if errorlevel 1 (
    echo [FAILED] Could not calculate the validated source state.
    goto FAIL
)

REM The record is written and read back, up to 5 times. A failed redirection
REM does not always set ERRORLEVEL, so the write is tested with || and the
REM read-back is the real check. A sync client or antivirus that holds the new
REM file for a moment is waited out instead of failing the run.
if not exist "%STUDIO_DIRECTORY%" mkdir "%STUDIO_DIRECTORY%" >nul 2>&1
set "RECORD_TRIES=0"

:RECORD_STATE_TRY
set /a RECORD_TRIES+=1
> "%VALIDATED_STATE%" echo %CURRENT_STATE%|| echo [..] Attempt %RECORD_TRIES%: the record could not be written.
findstr /x /i /c:"%CURRENT_STATE%" "%VALIDATED_STATE%" >nul 2>&1
if not errorlevel 1 goto RECORD_STATE_DONE
if %RECORD_TRIES% LSS 5 (
    echo [..] Attempt %RECORD_TRIES% of 5: the record is not readable yet, trying again.
    ping -n 2 127.0.0.1 >nul 2>&1
    goto RECORD_STATE_TRY
)

echo [FAILED] The written validation state could not be confirmed after 5 attempts.
echo          Record: %CD%\%VALIDATED_STATE%
if exist "%VALIDATED_STATE%" (
    echo          The record exists and holds:
    type "%VALIDATED_STATE%"
) else (
    echo          The record does not exist after it was written.
    echo          Windows Security ^(Controlled folder access^) or a sync client can block this.
)
echo          Expected:
echo          %CURRENT_STATE%
goto FAIL

:RECORD_STATE_DONE
echo [OK] The complete source state is now recorded as verified.
echo      %CURRENT_STATE%
echo.

REM ================================================================
REM Step 13: Launch Studio
REM ================================================================

:LAUNCH_STUDIO

echo [13/13] Starting BCC Studio...
call :NOTE "step 13 of 13: Starting BCC Studio... began %TIME%"
echo.

REM Every compiler that runs from here on is this release's, so no ledger of another release is
REM written again in this run; the seed of the release before, which step 6 runs to build this
REM one, writes its own ledger, which is why this is not done before step 6.
call :MOVE_OLD_LEDGERS

call :NOTE "ran %SEED% studio --detach, which builds Studio into build\cache when it changed"

"%SEED%" studio --detach

if errorlevel 1 (
    echo [FAILED] seed\bcc.exe studio --detach could not start Studio.
    echo          A failed first build of Studio is written to build\studio-launch.txt.
    goto FAIL_AFTER_ORGANIZE
)

call :NOTE_LEDGER "at the end"
call :NOTE "finished %DATE% %TIME%: Studio was started"

echo [OK] BCC Studio was started.
echo.
echo Compiler:
echo   %SEED%
echo.
echo Studio:
echo   %STUDIO_EXE%
echo.
echo Preserved artifacts:
echo   %RUN_OUTPUT%
echo.

REM The window stays open until a key is pressed, so what it printed can be read.
pause
exit /b 0

:READ_SEAL

set "SEALED="

if exist "%SEAL%" for /f "usebackq tokens=3" %%S in ("%SEAL%") do (
    if not defined SEALED set "SEALED=%%S"
)

exit /b 0

REM Sets HASHED to the SHA-256 of the file %~1 in small letters, or leaves it empty.
:HASH_FILE

set "HASHED="

for /f "skip=1 delims=" %%H in ('certutil -hashfile "%~1" SHA256 ^| findstr /v /i "certutil"') do (
    if not defined HASHED set "HASHED=%%H"
)

if defined HASHED set "HASHED=%HASHED: =%"

exit /b 0

REM Whether the SHA-256 in %~1 is one BCC vouches for: the sealed one, one BCC recorded in the
REM seed history, or one in the external anchor. Exit 0 when it is, 1 when it is not.
:TRUSTED_DIGEST

if /I "%~1"=="%SEALED%" exit /b 0

if exist "%SEED_HISTORY%" findstr /b /i /c:"%~1 " "%SEED_HISTORY%" >nul 2>&1 && exit /b 0

if defined BCC_SEED_ANCHOR if exist "%BCC_SEED_ANCHOR%" findstr /b /i /c:"%~1 " "%BCC_SEED_ANCHOR%" >nul 2>&1 && exit /b 0

exit /b 1

REM Takes the file %~1 as the seed to recover when nothing is chosen yet and its SHA-256 is one BCC
REM vouches for; a file that is not is said to be skipped and is not used.
:TRY_CANDIDATE

if defined FOUND exit /b 0

if not exist "%~1" exit /b 0

call :HASH_FILE "%~1"

if not defined HASHED exit /b 0

call :TRUSTED_DIGEST "%HASHED%"

if not errorlevel 1 goto TRY_CANDIDATE_TAKE

echo [..] Not used as a seed, its SHA-256 is not the sealed one and not one BCC recorded: "%~1"

exit /b 0

:TRY_CANDIDATE_TAKE

set "FOUND=%~1"

exit /b 0

REM The seed is checked before it is run: its SHA-256 must be the sealed one, and one BCC recorded
REM in the seed history (or the external anchor, when BCC_SEED_ANCHOR names a file). The first run
REM that finds no history records the seed it finds. Exit 0 when the seed may be run, 1 when not.
:SEED_TRUST

call :READ_SEAL
call :HASH_FILE "%SEED%"
set "ACTUAL=%HASHED%"

if not defined ACTUAL (
    echo [FAILED] The SHA-256 of seed\bcc.exe could not be calculated, so BCC does not run it.
    exit /b 1
)

if not defined SEALED (
    echo [FAILED] seed\bcc.exe.seal is missing or holds no digest, so nothing says that
    echo          seed\bcc.exe is the compiler BCC sealed. BCC does not run a compiler it cannot check.
    exit /b 1
)

if /I not "%SEALED%"=="%ACTUAL%" (
    echo [FAILED] seed\bcc.exe is not the compiler its seal names, so BCC does not run it.
    echo          seed\bcc.exe  %ACTUAL%
    echo          the seal       %SEALED%
    echo          If build\previous-seed.exe has the sealed SHA-256, copy it over seed\bcc.exe.
    echo          If seed\bcc.exe was replaced on purpose, seal it with a compiler you trust.
    exit /b 1
)

if exist "%SEED_HISTORY%" (
    findstr /b /i /c:"%ACTUAL% " "%SEED_HISTORY%" >nul 2>&1

    if errorlevel 1 (
        echo [FAILED] seed\bcc.exe matches its seal, but BCC never recorded it in
        echo          %SEED_HISTORY%
        echo          A compiler that was put there from outside is not run. If you put it there
        echo          on purpose, delete that file once and BCC records the seed it finds.
        exit /b 1
    )
) else (
    call :RECORD_SEED "first seen"
)

if defined BCC_SEED_ANCHOR (
    if exist "%BCC_SEED_ANCHOR%" (
        findstr /b /i /c:"%ACTUAL% " "%BCC_SEED_ANCHOR%" >nul 2>&1

        if errorlevel 1 (
            echo [FAILED] seed\bcc.exe is not in the external anchor named by BCC_SEED_ANCHOR,
            echo          so BCC does not run it. The anchor holds the SHA-256 of every seed BCC
            echo          sealed, in a place nothing in the BCC folder can change.
            exit /b 1
        )
    ) else (
        call :RECORD_SEED "first seen by the anchor"
    )
)

call :NOTE "seed sha256 %ACTUAL% is the sealed one and a recorded one"

exit /b 0

REM Records the SHA-256 in ACTUAL, with a label, in the seed history and in the external anchor
REM when there is one, and in neither twice.
:RECORD_SEED

if not exist "build\cache\" mkdir "build\cache" >nul 2>&1

call :APPEND_ONCE "%SEED_HISTORY%" "%~1"

if defined BCC_SEED_ANCHOR call :APPEND_ONCE "%BCC_SEED_ANCHOR%" "%~1"

exit /b 0

:APPEND_ONCE

if exist "%~1" findstr /b /i /c:"%ACTUAL% " "%~1" >nul 2>&1 && exit /b 0

>> "%~1" echo %ACTUAL% %~2 %DATE% %TIME%

call :NOTE "seed sha256 %ACTUAL% recorded in a seed record: %~2"

exit /b 0

:SYNC_GUIDE

REM Brings each .docx in docs\ to the release of this source tree (see Guides in the header). A
REM failure here is said and does not stop the run: a guide is not part of what BCC builds.

if not exist "docs\*.docx" exit /b 0

set "BCC_REL=%WANTED%"
set "BCC_WORK=%CD%\build\cache"
set "BCC_BACK=%CD%\%RUN_OUTPUT%"

echo [..] Checking that the guides in docs name release %WANTED%...
echo.

call :NOTE "step 3 of 13: the guides in docs\ are brought to release %WANTED%"

powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; Add-Type -AssemblyName System.IO.Compression.FileSystem; $rel=$env:BCC_REL; $rx='(?<=<w:t(?: [^>]*)?>[^<]*)(?<![0-9.])1\.[0-9]{1,4}\.[0-9]{1,3}(?![0-9.])'; $part='^word/(document|header[0-9]*|footer[0-9]*|footnotes|endnotes)\.xml$'; $enc=New-Object System.Text.UTF8Encoding($false); foreach($f in @(Get-ChildItem -Path 'docs' -Filter '*.docx' -File)){ $z=$null; $tmp=Join-Path $env:BCC_WORK ($f.Name+'.new'); try{ Copy-Item -LiteralPath $f.FullName -Destination $tmp -Force; $z=[System.IO.Compression.ZipFile]::Open($tmp,'Update'); $changed=0; foreach($e in @($z.Entries)){ if($e.FullName -match $part){ $s=New-Object System.IO.StreamReader($e.Open(),$enc); $x=$s.ReadToEnd(); $s.Close(); $y=[regex]::Replace($x,$rx,$rel); if($y -cne $x){ $name=$e.FullName; $e.Delete(); $n=$z.CreateEntry($name); $w=New-Object System.IO.StreamWriter($n.Open(),$enc); $w.Write($y); $w.Close(); $changed++ } } } $z.Dispose(); $z=$null; if($changed -gt 0){ Copy-Item -LiteralPath $f.FullName -Destination (Join-Path $env:BCC_BACK ('guide-before-'+$f.Name)) -Force; Move-Item -LiteralPath $tmp -Destination $f.FullName -Force; Write-Host ('[OK] '+$f.Name+' now names release '+$rel+'.') } else { Remove-Item -LiteralPath $tmp -Force; Write-Host ('[OK] '+$f.Name+' already names release '+$rel+'.') } } catch { if($z){ $z.Dispose() }; if(Test-Path -LiteralPath $tmp){ Remove-Item -LiteralPath $tmp -Force -ErrorAction SilentlyContinue }; Write-Host ('[..] '+$f.Name+' could not be brought to release '+$rel+': '+$_.Exception.Message) } } exit 0"

if errorlevel 1 (
    echo [..] The guides in docs could not be checked. This does not stop BCC.
    call :NOTE "the guides in docs\ could not be checked for release %WANTED%"
)

echo.

exit /b 0

REM ================================================================
REM The run record
REM ================================================================
REM One line to the run record, when there is one. The text is the launcher's own, or a name
REM that passed the checks of an update, so it holds nothing cmd.exe would take for a command.

:NOTE

if defined RUN_RECORD >> "%RUN_RECORD%" echo %~1

exit /b 0

REM One entry of an update, as added when no such file is in the BCC folder yet and as
REM replaced when there is, written before any file is copied. A folder in the list is not a
REM file, and a wrapped update has its folder's name taken off the front.

:RECORD_UPDATE_ENTRY

set "ENTRY=%~1"

if "%ENTRY:~-1%"=="/" exit /b 0

if defined UPDATE_STRIP for /f "tokens=1,* delims=/" %%a in ("%ENTRY%") do set "ENTRY=%%b"

set "ENTRY=%ENTRY:/=\%"

if exist "%ENTRY%" goto RECORD_REPLACED

set /a UPDATE_ADDED+=1
call :NOTE "added %ENTRY%"
exit /b 0

:RECORD_REPLACED

set /a UPDATE_REPLACED+=1
call :NOTE "replaced %ENTRY%"
exit /b 0

REM ================================================================
REM Build a compiler of this release with a seed of another one
REM ================================================================
REM A compiler written in itself gets from one release to the next this way: the seed builds
REM cli.bcc, which a bcc.exe of another release is allowed to do, and the result is a
REM compiler of this release. It then does the repair and the reseal.

:BUILD_INTERMEDIATE

echo [..] Building build\next.exe from cli.bcc.
echo.

call :NOTE "ran %SEED% cli.bcc build\next.exe"

if exist "build\next.exe" (
    call :MOVE_WITH_RETRY "build\next.exe" "%RUN_OUTPUT%\preexisting-next.exe"

    if errorlevel 1 (
        echo [FAILED] Could not preserve the preexisting build\next.exe.
        exit /b 1
    )
)

"%SEED%" cli.bcc "build\next.exe"

if errorlevel 1 (
    echo [FAILED] %SEED% could not build cli.bcc.
    echo          The compiler error is shown above.
    echo          Each release is built by the one before it. If this source is several
    echo          releases ahead of the seed, apply the updates in between first, oldest
    echo          first, by putting them in .bcc-updates.
    exit /b 1
)

if not exist "build\next.exe" (
    echo [FAILED] Compilation reported success, but build\next.exe was not created.
    exit /b 1
)

"build\next.exe" version >nul 2>&1

if errorlevel 1 (
    echo [FAILED] build\next.exe was created but does not execute.
    exit /b 1
)

echo [OK] Intermediate compiler built and executed.
echo.
exit /b 0

REM ================================================================
REM Put every source file and document in the layout bcc fmt gives it
REM ================================================================
REM tests\structure.bcc requires every .bcc file and every document of docs\ to be exactly
REM what bcc fmt writes, so this is done for the person, by the compiler of this release,
REM before anything is rebuilt. The fixtures of tests\commands, tests\programs, and
REM tests\fixtures are written as they are on purpose and are left alone.

:REPAIR_LAYOUT

set "REPAIR_COMPILER=%~1"
set "REPAIR_SEEN=0"
set "REPAIR_CHANGED=0"
set "REPAIR_FAILED=0"

for %%F in (cli.bcc version.bcc) do call :REPAIR_ONE "%%F"
for %%F in (compiler\*.bcc tests\*.bcc tests\support\*.bcc docs\*.bccdoc examples\*.bcc) do call :REPAIR_ONE "%%F"
for /r "runtime" %%F in (*.bcc) do call :REPAIR_ONE "%%F"
for /r "tools" %%F in (*.bcc) do call :REPAIR_ONE "%%F"
if exist "programs\" for /r "programs" %%F in (*.bcc *.bccdoc) do call :REPAIR_ONE "%%F"

echo.

if %REPAIR_FAILED% GTR 0 (
    echo [FAILED] bcc fmt could not read %REPAIR_FAILED% file^(s^), shown above.
    echo          A file it cannot read is a file BCC cannot build either.
    exit /b 1
)

if %REPAIR_CHANGED% GTR 0 (
    echo [OK] %REPAIR_CHANGED% of %REPAIR_SEEN% files were put in the layout bcc fmt gives.
) else (
    echo [OK] All %REPAIR_SEEN% files were already in the layout bcc fmt gives.
)

echo.
exit /b 0

:REPAIR_ONE

REM *.bcc also finds .bccv and .bccpkg files through their short names, and bcc fmt lays
REM out only the two kinds of file it knows.
if /I not "%~x1"==".bcc" if /I not "%~x1"==".bccdoc" exit /b 0

set "REPAIR_PATH=%~1"
call set "REPAIR_PATH=%%REPAIR_PATH:%CD%\=%%"
set /a REPAIR_SEEN+=1

"%REPAIR_COMPILER%" fmt "%REPAIR_PATH%" > "build\fmt-one.txt" 2>&1

if errorlevel 1 (
    set /a REPAIR_FAILED+=1
    echo   [FAILED] bcc fmt %REPAIR_PATH%
    type "build\fmt-one.txt"
    exit /b 0
)

findstr /b /c:"FORMATTED" "build\fmt-one.txt" >nul 2>&1

if not errorlevel 1 (
    set /a REPAIR_CHANGED+=1
    echo   [FIXED] %REPAIR_PATH%
    call :NOTE "fixed layout of %REPAIR_PATH%"
)

exit /b 0

REM ================================================================
REM Apply the updates waiting in .bcc-updates
REM ================================================================
REM An update is a zip. Nothing of it is read as BCC reads a program: it is checked first
REM as a list of names, by what it is and where it goes, and only a zip that passes every
REM check is opened and copied over the BCC folder. The checks are the ones that decide what
REM may be in the BCC folder at all (tests\structure.bcc), so an update cannot bring
REM anything the structure test would refuse.

:APPLY_UPDATES

set "UPDATE_COUNT=0"

if not exist ".bcc-updates\" (
    mkdir ".bcc-updates" >nul 2>&1
    call :NOTE "folder made .bcc-updates"
    echo [OK] Made .bcc-updates. To update BCC, put an update zip and its .sha256 there
    echo      and run this launcher again.
    echo.
    exit /b 0
)

set "UPDATE_WAITING="

for /f "delims=" %%Z in ('dir /b /a-d /o:d ".bcc-updates\*.zip" 2^>nul') do set "UPDATE_WAITING=1"

if not defined UPDATE_WAITING (
    echo [OK] No update is waiting in .bcc-updates.
    echo.
    exit /b 0
)

where tar >nul 2>&1

if errorlevel 1 (
    echo [FAILED] An update is waiting, but this Windows has no tar.exe to open it.
    exit /b 1
)

for /f "delims=" %%Z in ('dir /b /a-d /o:d ".bcc-updates\*.zip" 2^>nul') do (
    call :APPLY_ONE_UPDATE ".bcc-updates\%%Z"

    if errorlevel 1 exit /b 1
)

echo [OK] %UPDATE_COUNT% update^(s^) applied. The tree has changed, so the complete pipeline runs.
echo.
exit /b 0

:APPLY_ONE_UPDATE

set "UPDATE_ZIP=%~1"
set "UPDATE_NAME=%~nx1"
set "UPDATE_LIST=build\update-list.txt"
set "UPDATE_BAD=build\update-bad.txt"
set "UPDATE_WORK=build\update-work"
set "UPDATE_STRIP="
set "UPDATE_HEAD="
set "UPDATE_FORM="

echo [..] Update found: %UPDATE_NAME%

REM 1. The zip must be the zip its hash names. The hash is read from the .sha256 beside the zip,
REM which finds a damaged or swapped zip and not a forged pair: whoever can write .bcc-updates can
REM write both. With BCC_STRICT_UPDATES=yes the hash is typed or pasted instead, from a place the
REM person trusts (the message that sent the update), and the file beside the zip is not read.
set "UPDATE_WANT="

if /I "%BCC_STRICT_UPDATES%"=="yes" goto UPDATE_TYPED_HASH

if not exist "%UPDATE_ZIP%.sha256" (
    echo [FAILED] %UPDATE_NAME%.sha256 is not beside the update. An update is applied only
    echo          with the SHA-256 of its zip, in a file of that name.
    goto UPDATE_REFUSED
)

for /f "usebackq tokens=1" %%H in ("%UPDATE_ZIP%.sha256") do (
    if not defined UPDATE_WANT set "UPDATE_WANT=%%H"
)

goto UPDATE_HASH_KNOWN

:UPDATE_TYPED_HASH

echo [..] BCC_STRICT_UPDATES is yes: type or paste the SHA-256 of this update, from a place you
echo      trust, and press Enter. The file beside the zip is not read.

set /p UPDATE_WANT=SHA-256: 

if defined UPDATE_WANT set "UPDATE_WANT=%UPDATE_WANT: =%"

call :NOTE "strict updates: the SHA-256 of %UPDATE_NAME% was typed"

:UPDATE_HASH_KNOWN

set "UPDATE_HAVE="

for /f "skip=1 delims=" %%H in ('certutil -hashfile "%UPDATE_ZIP%" SHA256 ^| findstr /v /i "certutil"') do (
    if not defined UPDATE_HAVE set "UPDATE_HAVE=%%H"
)

if defined UPDATE_HAVE set "UPDATE_HAVE=%UPDATE_HAVE: =%"

if not defined UPDATE_WANT (
    echo [FAILED] %UPDATE_NAME%.sha256 holds no hash.
    goto UPDATE_REFUSED
)

if not defined UPDATE_HAVE (
    echo [FAILED] The SHA-256 of %UPDATE_NAME% could not be calculated.
    goto UPDATE_REFUSED
)

if /I not "%UPDATE_WANT%"=="%UPDATE_HAVE%" (
    echo [FAILED] %UPDATE_NAME% is not the zip its .sha256 names.
    echo          Wanted: %UPDATE_WANT%
    echo          Found:  %UPDATE_HAVE%
    goto UPDATE_REFUSED
)

REM 2. Its size, and the names in it, before any of it is opened.
for %%S in ("%UPDATE_ZIP%") do set "UPDATE_BYTES=%%~zS"

if %UPDATE_BYTES% GTR 67108864 (
    echo [FAILED] %UPDATE_NAME% is over 64 MiB, which no BCC update is.
    goto UPDATE_REFUSED
)

tar -tf "%UPDATE_ZIP%" > "%UPDATE_LIST%" 2>nul

if errorlevel 1 (
    echo [FAILED] %UPDATE_NAME% is not a zip that tar.exe can read.
    goto UPDATE_REFUSED
)

set "UPDATE_ENTRIES=0"

for /f %%N in ('find /c /v "" ^< "%UPDATE_LIST%"') do set "UPDATE_ENTRIES=%%N"

if %UPDATE_ENTRIES% LSS 1 (
    echo [FAILED] %UPDATE_NAME% holds nothing.
    goto UPDATE_REFUSED
)

if %UPDATE_ENTRIES% GTR 5000 (
    echo [FAILED] %UPDATE_NAME% holds %UPDATE_ENTRIES% entries, and no BCC update holds more than 5000.
    goto UPDATE_REFUSED
)

REM A zip of a few kilobytes can unpack to gigabytes. The size each entry says it has is added up
REM before anything is opened, and a zip whose entries say they hold more than 128 MiB, which is
REM many times all of BCC's source, is refused whole. Exit code 2 is over the limit, and any other
REM failure to read the sizes refuses the zip as well.
powershell.exe -NoProfile -Command "Add-Type -AssemblyName System.IO.Compression.FileSystem; $p=(Resolve-Path -LiteralPath '%UPDATE_ZIP%').Path; $z=[System.IO.Compression.ZipFile]::OpenRead($p); $t=0; foreach($e in $z.Entries){$t+=$e.Length}; $z.Dispose(); if($t -gt 134217728){exit 2}" >nul 2>&1

if errorlevel 2 (
    echo [FAILED] %UPDATE_NAME% says it holds more than 128 MiB once unpacked, and no BCC update does.
    goto UPDATE_REFUSED
)

if errorlevel 1 (
    echo [FAILED] The unpacked size of %UPDATE_NAME% could not be read from the zip.
    goto UPDATE_REFUSED
)

REM A name with two dots, a colon, a quote, a .bcc- folder, a short 8.3 form, or a character that cmd.exe
REM treats as its own is never a name of BCC's.
type nul > "%UPDATE_BAD%"

findstr /c:".." /c:":" /c:".bcc-" "%UPDATE_LIST%" >> "%UPDATE_BAD%" 2>nul
findstr /r /c:"~[0-9]" /c:"[!%%^&()*?<>|]" "%UPDATE_LIST%" >> "%UPDATE_BAD%" 2>nul
type "%UPDATE_LIST%" | find """" >> "%UPDATE_BAD%" 2>nul

call :UPDATE_BAD_FOUND "a name that BCC does not have"

if errorlevel 1 goto UPDATE_REFUSED

REM A part of a name that Windows keeps for a device (with or without an ending) opens the
REM device and not a file, so a file of that name cannot be made, read, or deleted the usual way.
REM Studio, the package tool, and storage refuse these names, and an update must not be the one
REM way in. Each device is tried at the start of a name and after a slash, followed by a point or
REM a slash, in any case.
type nul > "%UPDATE_BAD%"

findstr /r /i /c:"^con[./]" /c:"/con[./]" /c:"^prn[./]" /c:"/prn[./]" /c:"^aux[./]" /c:"/aux[./]" /c:"^nul[./]" /c:"/nul[./]" /c:"^com[1-9][./]" /c:"/com[1-9][./]" /c:"^lpt[1-9][./]" /c:"/lpt[1-9][./]" "%UPDATE_LIST%" >> "%UPDATE_BAD%" 2>nul

call :UPDATE_BAD_FOUND "a part of a name that Windows keeps for a device"

if errorlevel 1 goto UPDATE_REFUSED

REM The zip holds the BCC folder's files at its top, or all inside one folder whose name is
REM letters, digits, and _ . - only.
findstr /x /c:"version.bcc" "%UPDATE_LIST%" >nul 2>&1

if not errorlevel 1 set "UPDATE_FORM=flat"

if not defined UPDATE_FORM (
    findstr /r /c:"^[0-9A-Za-z_.-]*/version\.bcc$" "%UPDATE_LIST%" >nul 2>&1

    if not errorlevel 1 (
        set "UPDATE_FORM=wrapped"
        set "UPDATE_HEAD=[0-9A-Za-z_.-]*/"
        set "UPDATE_STRIP=--strip-components=1"
    )
)

if not defined UPDATE_FORM (
    echo [FAILED] %UPDATE_NAME% has no version.bcc, so it is not an update of BCC.
    goto UPDATE_REFUSED
)

REM Only the entry files and the known folders, which is all the BCC folder may hold. Not
REM seed, not build, not this launcher.
type nul > "%UPDATE_BAD%"

findstr /v /r /i /c:"^%UPDATE_HEAD%cli\.bcc$" /c:"^%UPDATE_HEAD%version\.bcc$" /c:"^%UPDATE_HEAD%compiler/" /c:"^%UPDATE_HEAD%docs/" /c:"^%UPDATE_HEAD%examples/" /c:"^%UPDATE_HEAD%programs/" /c:"^%UPDATE_HEAD%runtime/" /c:"^%UPDATE_HEAD%tests/" /c:"^%UPDATE_HEAD%tools/" /c:"^%UPDATE_HEAD%$" "%UPDATE_LIST%" >> "%UPDATE_BAD%" 2>nul

call :UPDATE_BAD_FOUND "a place outside the entry files and the known folders of BCC"

if errorlevel 1 goto UPDATE_REFUSED

REM Only BCC source and the data its tests need: the file types tests\structure.bcc allows.
type nul > "%UPDATE_BAD%"

findstr /v /r /i /c:"\.bcc$" /c:"\.bccdoc$" /c:"\.bccv$" /c:"\.seal$" /c:"\.expected$" /c:"\.exit$" /c:"\.args$" /c:"\.input$" /c:"\.bccpkg$" /c:"/$" "%UPDATE_LIST%" >> "%UPDATE_BAD%" 2>nul

call :UPDATE_BAD_FOUND "a kind of file that is not BCC source or test data"

if errorlevel 1 goto UPDATE_REFUSED

REM 3. Open it in a folder of its own, and check what came out.
if exist "%UPDATE_WORK%" rmdir /s /q "%UPDATE_WORK%"

mkdir "%UPDATE_WORK%" >nul 2>&1

tar -xf "%UPDATE_ZIP%" -C "%UPDATE_WORK%" %UPDATE_STRIP% >nul 2>&1

if errorlevel 1 (
    echo [FAILED] tar.exe could not open %UPDATE_NAME%.
    goto UPDATE_REFUSED
)

if not exist "%UPDATE_WORK%\version.bcc" (
    echo [FAILED] %UPDATE_NAME% did not open to a BCC folder.
    goto UPDATE_REFUSED
)

REM 4. Never an older release than the one installed.
set "UPDATE_NEW="

for /f tokens^=2^ delims^=^" %%V in ('findstr /c:"give " "%UPDATE_WORK%\version.bcc"') do (
    if not defined UPDATE_NEW set "UPDATE_NEW=%%V"
)

set "UPDATE_OLD="

for /f tokens^=2^ delims^=^" %%V in ('findstr /c:"give " "version.bcc"') do (
    if not defined UPDATE_OLD set "UPDATE_OLD=%%V"
)

echo %UPDATE_NEW%| findstr /r /x /c:"[0-9][0-9]*\.[0-9][0-9]*\.[0-9][0-9]*" >nul 2>&1

if errorlevel 1 (
    echo [FAILED] The release in %UPDATE_NAME% is not a release number.
    goto UPDATE_REFUSED
)

echo %UPDATE_OLD%| findstr /r /x /c:"[0-9][0-9]*\.[0-9][0-9]*\.[0-9][0-9]*" >nul 2>&1

if errorlevel 1 (
    echo [FAILED] The release installed here could not be read from version.bcc.
    goto UPDATE_STOP
)

call :VERSION_ORDER "%UPDATE_NEW%" "%UPDATE_OLD%"

if "%VERSION_SMALLER%"=="1" (
    echo [FAILED] %UPDATE_NAME% is release %UPDATE_NEW%, which is older than the release
    echo          installed here, %UPDATE_OLD%. BCC does not go back.
    goto UPDATE_REFUSED
)

REM 5. Keep what is replaced, then replace it.
set /a UPDATE_NUMBER=UPDATE_COUNT+1
set "UPDATE_BACKUP=%RUN_OUTPUT%\before-update-%UPDATE_NUMBER%"

mkdir "%UPDATE_BACKUP%" >nul 2>&1
call :NOTE "folder made %UPDATE_BACKUP% (what the update replaces is kept there)"

REM Each file of the update is told as added or replaced, before any of it is copied.
set "UPDATE_ADDED=0"
set "UPDATE_REPLACED=0"
call :NOTE "update %UPDATE_NAME% release %UPDATE_OLD% to %UPDATE_NEW% sha256 %UPDATE_HAVE%"

for /f "usebackq delims=" %%N in ("%UPDATE_LIST%") do call :RECORD_UPDATE_ENTRY "%%N"

for %%D in (compiler docs examples programs runtime tests tools) do (
    if exist "%%D\" (
        xcopy "%%D" "%UPDATE_BACKUP%\%%D\" /e /i /q /y >nul 2>&1

        if errorlevel 2 (
            echo [FAILED] Could not keep %%D before the update replaces it.
            goto UPDATE_STOP
        )
    )
)

copy /y "cli.bcc" "%UPDATE_BACKUP%\" >nul 2>&1

if errorlevel 1 (
    echo [FAILED] Could not keep cli.bcc before the update replaces it.
    goto UPDATE_STOP
)

copy /y "version.bcc" "%UPDATE_BACKUP%\" >nul 2>&1

if errorlevel 1 (
    echo [FAILED] Could not keep version.bcc before the update replaces it.
    goto UPDATE_STOP
)

xcopy "%UPDATE_WORK%\*" "." /e /y /i /q >nul 2>&1

if errorlevel 1 (
    echo [FAILED] The update could not be copied into the BCC folder.
    echo          What it replaced is in %UPDATE_BACKUP%.
    goto UPDATE_STOP
)

rmdir /s /q "%UPDATE_WORK%" >nul 2>&1

if not exist ".bcc-updates\applied\" (
    mkdir ".bcc-updates\applied" >nul 2>&1
    call :NOTE "folder made .bcc-updates\applied"
)

move /y "%UPDATE_ZIP%" ".bcc-updates\applied\" >nul 2>&1
move /y "%UPDATE_ZIP%.sha256" ".bcc-updates\applied\" >nul 2>&1

>> ".bcc-updates\applied\applied.txt" echo %DATE% %TIME%  %UPDATE_NAME%  release %UPDATE_OLD% to %UPDATE_NEW%  added %UPDATE_ADDED%  replaced %UPDATE_REPLACED%  sha256 %UPDATE_HAVE%
call :NOTE "applied %UPDATE_NAME%: %UPDATE_ADDED% file(s) added, %UPDATE_REPLACED% replaced"

set /a UPDATE_COUNT+=1

echo [OK] Applied %UPDATE_NAME%, release %UPDATE_NEW%. What it replaced is in:
echo      %UPDATE_BACKUP%
echo.
exit /b 0

REM An update that fails a check is moved aside whole, so it is not tried again and nothing of
REM it is in the BCC folder.
:UPDATE_REFUSED

if exist "%UPDATE_WORK%" rmdir /s /q "%UPDATE_WORK%" >nul 2>&1

if not exist ".bcc-updates\refused\" (
    mkdir ".bcc-updates\refused" >nul 2>&1
    call :NOTE "folder made .bcc-updates\refused"
)
call :NOTE "refused %UPDATE_NAME%, moved to .bcc-updates\refused: nothing of it was applied"

move /y "%UPDATE_ZIP%" ".bcc-updates\refused\" >nul 2>&1

if exist "%UPDATE_ZIP%.sha256" move /y "%UPDATE_ZIP%.sha256" ".bcc-updates\refused\" >nul 2>&1

echo          The update was refused whole and moved to .bcc-updates\refused. Nothing in
echo          the BCC folder was changed by it.
echo.
exit /b 1

REM A step that is not the update's fault stops the run and leaves the update where it is.
:UPDATE_STOP

if exist "%UPDATE_WORK%" rmdir /s /q "%UPDATE_WORK%" >nul 2>&1

echo.
exit /b 1

REM Says what a check found. build\update-bad.txt holds the names that failed it.
:UPDATE_BAD_FOUND

for %%S in ("%UPDATE_BAD%") do set "UPDATE_BAD_BYTES=%%~zS"

if "%UPDATE_BAD_BYTES%"=="0" exit /b 0

echo [FAILED] %UPDATE_NAME% holds %~1:
type "%UPDATE_BAD%"
exit /b 1

REM Sets VERSION_SMALLER to 1 when release %~1 is older than release %~2. Both are numbers
REM written as three groups of digits, which the caller has checked.
:VERSION_ORDER

set "VERSION_SMALLER=0"

for /f "tokens=1-3 delims=." %%a in ("%~1") do (
    set "VERSION_A1=%%a"
    set "VERSION_A2=%%b"
    set "VERSION_A3=%%c"
)

for /f "tokens=1-3 delims=." %%a in ("%~2") do (
    set "VERSION_B1=%%a"
    set "VERSION_B2=%%b"
    set "VERSION_B3=%%c"
)

if %VERSION_A1% LSS %VERSION_B1% (
    set "VERSION_SMALLER=1"
    exit /b 0
)

if %VERSION_A1% GTR %VERSION_B1% exit /b 0

if %VERSION_A2% LSS %VERSION_B2% (
    set "VERSION_SMALLER=1"
    exit /b 0
)

if %VERSION_A2% GTR %VERSION_B2% exit /b 0

if %VERSION_A3% LSS %VERSION_B3% set "VERSION_SMALLER=1"

exit /b 0

REM ================================================================
REM Say which tests failed, in one place
REM ================================================================
REM After a failed verify, every build\NAME-tests.out is read: its FAIL lines are
REM shown under its name, and a file that is empty is named as a test program that
REM stopped before it printed its first result (a crash, not a failed claim), so the
REM person sees what to send without opening the run folder.
:SUMMARIZE_TESTS
echo.
echo [..] What failed, test by test:
set "SUMMARY_FOUND="
for %%F in ("build\*-tests.out") do (
    if "%%~zF"=="0" (
        set "SUMMARY_FOUND=1"
        echo   %%~nF stopped before its first result ^(send build\%%~nF.err^)
    ) else (
        findstr /b /c:"FAIL " "%%F" >nul 2>&1
        if not errorlevel 1 (
            set "SUMMARY_FOUND=1"
            echo   %%~nF:
            for /f "usebackq delims=" %%L in (`findstr /b /c:"FAIL " "%%F"`) do echo     %%L
            if exist "build\%%~nF.err" for /f "usebackq delims=" %%L in (`findstr /b /c:"CHECK FAIL" "build\%%~nF.err"`) do echo       %%L
            for /f "usebackq delims=" %%L in (`findstr /b /c:"DETAIL " "%%F"`) do echo       %%L
            if exist "build\%%~nF.err" for /f "usebackq delims=" %%L in (`findstr /b /c:"EVENT " "build\%%~nF.err"`) do echo       %%L
        )
    )
)
if exist "build\doc-examples\" for %%F in ("build\doc-examples\*.out") do call :SUMMARIZE_EXAMPLE "%%~nF"
if not defined SUMMARY_FOUND echo   No test file failed; the step that failed is in the FAIL lines above.
if exist "build\ledger.out" findstr /b /c:"LEDGER BROKEN" "build\ledger.out" >nul 2>&1
if exist "build\ledger.out" if not errorlevel 1 call :EXPLAIN_LEDGER
exit /b 0

REM A ledger that is not whole, said in words: each PROBLEM line of bcc ledger, and what it
REM means. The ledger is how BCC shows what it did, so a file of it that lost its first lines
REM or was removed fails verify, and nothing in BCC removes or shortens a file of it.
:EXPLAIN_LEDGER
echo.
echo [..] The ledger is not whole:
for /f "usebackq delims=" %%L in (`findstr /b /c:"PROBLEM " "build\ledger.out"`) do echo       %%L
echo.
echo      A file of the ledger lost lines, or files of it were removed, while BCC ran. Nothing
echo      in BCC removes or shortens a file of the ledger, so another program did: a sync
echo      client such as OneDrive, a Git tool that discards or cleans files, a virus scanner,
echo      or a clean-up. Leave the .bcc-ledger- folders alone while BCC runs, keep them out of
echo      Git, and keep the BCC folder outside a synced folder if this happens again.
echo      A line that says it is number 126 at line 1 means the first 125 lines are gone.
call :NOTE "the ledger was not whole during verify: see the PROBLEM lines above"
exit /b 0

REM A document example that failed in this run, when its output is not what the prints rows
REM after it say: what it printed, and what the document says, so the difference is on the screen.
:SUMMARIZE_EXAMPLE
REM build\doc-examples keeps what an earlier run left there, so an example is shown only when
REM the steps of this run (build\verify-steps.txt, which is new for each run) say it failed.
if not exist "build\verify-steps.txt" exit /b 0
findstr /b /c:"FAIL " "build\verify-steps.txt" > "build\failed-steps.txt" 2>nul
findstr /c:"doc-examples/%~1.out" "build\failed-steps.txt" >nul 2>&1
if errorlevel 1 exit /b 0
if not exist "build\doc-examples\%~1.expected" exit /b 0
fc "build\doc-examples\%~1.out" "build\doc-examples\%~1.expected" >nul 2>&1
if not errorlevel 1 exit /b 0
set "SUMMARY_FOUND=1"
echo   %~1 printed:
type "build\doc-examples\%~1.out"
echo   and the document says:
type "build\doc-examples\%~1.expected"
exit /b 0

REM ================================================================
REM What verify did, in the run record and on the screen
REM ================================================================
REM How many steps passed and failed, which failed, and what BCC printed on its error channel.
REM The failed steps and the error text are copied from files and not written with echo, so
REM nothing in them is read as a command.

:VERIFY_RECORD

set "VERIFY_PASSED=0"
set "VERIFY_STEPS_FAILED=0"
set "VERIFY_ERROR_BYTES=0"

if exist "build\verify-steps.txt" (
    for /f %%N in ('findstr /b /c:"PASS " "build\verify-steps.txt" ^| find /c /v ""') do set "VERIFY_PASSED=%%N"
    for /f %%N in ('findstr /b /c:"FAIL " "build\verify-steps.txt" ^| find /c /v ""') do set "VERIFY_STEPS_FAILED=%%N"
)

call :NOTE "verify steps: %VERIFY_PASSED% passed, %VERIFY_STEPS_FAILED% failed"

if not "%VERIFY_STEPS_FAILED%"=="0" (
    >> "%RUN_RECORD%" echo failed steps of verify:
    findstr /b /c:"FAIL " "build\verify-steps.txt" >> "%RUN_RECORD%" 2>nul
)

REM What the tests said with note while they ran (the EVENT lines of build\*-tests.err), such as a
REM test that needed a second try. They are in the run record and on the screen whether verify
REM passed or not, so a retry that was needed is never silent.
set "VERIFY_EVENT_BYTES=0"
findstr /b /c:"EVENT " "build\*-tests.err" > "build\verify-events.txt" 2>nul
for %%E in ("build\verify-events.txt") do set "VERIFY_EVENT_BYTES=%%~zE"

if not "%VERIFY_EVENT_BYTES%"=="0" (
    echo.
    echo [..] The tests said this while they ran ^(a test that needed another try says so here^):
    type "build\verify-events.txt"
    >> "%RUN_RECORD%" echo what the tests said with note while verify ran:
    type "build\verify-events.txt" >> "%RUN_RECORD%"
)

if exist "build\verify-errors.txt" for %%E in ("build\verify-errors.txt") do set "VERIFY_ERROR_BYTES=%%~zE"

if "%VERIFY_ERROR_BYTES%"=="0" exit /b 0

echo.
echo [..] BCC printed this on its error channel while it verified:
type "build\verify-errors.txt"

>> "%RUN_RECORD%" echo what BCC printed on its error channel while it verified:
type "build\verify-errors.txt" >> "%RUN_RECORD%"

findstr /c:"the ledger cannot be" "build\verify-errors.txt" >nul 2>&1

if errorlevel 1 exit /b 0

echo.
echo [..] The ledger could not be written. BCC waits about six seconds for a file that another
echo      program holds and then stops, because it does not run what it cannot record. The
echo      message above says why. If it says the file or the folder is not there, something
echo      removed it while BCC ran, so leave the .bcc-ledger- folders alone while BCC runs. If it says another
echo      program has the file open, a sync client or a virus scanner held it: exclude the
echo      .bcc-ledger- folders from it, or move the BCC folder out of a synced folder.
call :NOTE "the ledger could not be written during verify: see the error text above"

exit /b 0

REM ================================================================
REM The ledger folders and the digest of the seed, in the run record
REM ================================================================

:MOVE_OLD_LEDGERS

REM BCC reads only the ledger of its own release, .bcc-ledger- and the release, so a ledger left
REM by an earlier release is never read again; each full run adds about five megabytes of one.
REM It is kept and not deleted: the whole folder is moved to build\output\ledgers, out of the top
REM of the BCC folder and out of what OneDrive syncs beside the source, or its files are moved
REM into the folder of that release that is there already. A folder that cannot be moved, because
REM a program of that release still has a file of it open, is left where it is and said so;
REM nothing stops for it.
for /d %%D in (".bcc-ledger-*") do (
    if /I not "%%~nxD"==".bcc-ledger-%WANTED%" call :MOVE_OLD_LEDGER "%%~nxD"
)

exit /b 0

:MOVE_OLD_LEDGER

if not exist "build\output\ledgers\" (
    mkdir "build\output\ledgers" >nul 2>&1
    call :NOTE "folder made build\output\ledgers"
)

if exist "build\output\ledgers\%~1\" goto MOVE_OLD_LEDGER_INTO

move "%~1" "build\output\ledgers\%~1" >nul 2>&1

if exist "%~1\" (
    echo [..] %~1 is the ledger of another release and could not be moved now: a program of
    echo      that release may still have it open. It is left where it is.
    call :NOTE "%~1 could not be moved to build\output\ledgers and was left in place"
    exit /b 0
)

echo [OK] %~1, the ledger of another release, was moved to build\output\ledgers.
call :NOTE "moved %~1 to build\output\ledgers"
exit /b 0

REM A ledger of that release is already in build\output\ledgers, from a run before this one, so
REM each file is moved into it. A ledger file's name is its time and a random number, so two runs
REM do not make the same name; a file whose name is there already is left where it is and never
REM written over, and the folder is taken away only when it is empty (rd without /s).
:MOVE_OLD_LEDGER_INTO

for %%F in ("%~1\*") do (
    if not exist "build\output\ledgers\%~1\%%~nxF" move "%%F" "build\output\ledgers\%~1\" >nul 2>&1
)

rd "%~1" >nul 2>&1

if exist "%~1\" (
    echo [..] %~1 is the ledger of another release, and not all of it could be moved into
    echo      build\output\ledgers\%~1 now. What is left stays where it is.
    call :NOTE "%~1 was moved into build\output\ledgers\%~1 in part; what is left stays in place"
    exit /b 0
)

echo [OK] %~1, the ledger of another release, was moved into build\output\ledgers\%~1.
call :NOTE "moved %~1 into build\output\ledgers\%~1"
exit /b 0

:NOTE_LEDGER

set "LEDGER_SEEN="

for /d %%D in (".bcc-ledger-*") do (
    set "LEDGER_SEEN=1"
    call :NOTE_LEDGER_ONE "%%D" "%~1"
)

if not defined LEDGER_SEEN call :NOTE "%~1: there is no .bcc-ledger- folder"

exit /b 0

:NOTE_LEDGER_ONE

set "LEDGER_FILES=0"

for /f %%N in ('dir /b "%~1\*.led" 2^>nul ^| find /c /v ""') do set "LEDGER_FILES=%%N"

call :NOTE "%~2: ledger folder %~1 holds %LEDGER_FILES% file(s)"

exit /b 0

:NOTE_SEED_DIGEST

set "DIGEST_NOW="

if not exist "%SEED%" (
    call :NOTE "%~1: there is no seed"
    exit /b 0
)

for /f "skip=1 delims=" %%H in ('certutil -hashfile "%SEED%" SHA256 ^| findstr /v /i "certutil"') do (
    if not defined DIGEST_NOW set "DIGEST_NOW=%%H"
)

if defined DIGEST_NOW set "DIGEST_NOW=%DIGEST_NOW: =%"

call :NOTE "%~1: seed sha256 %DIGEST_NOW%"

exit /b 0

REM ================================================================
REM Say which computer this is
REM ================================================================

:SHOW_COMPUTER

set "WINDOWS_VERSION=not reported"

for /f "delims=" %%V in ('ver') do set "WINDOWS_VERSION=%%V"

set "PROCESSOR_NAME=%PROCESSOR_ARCHITECTURE%"

if /I "%PROCESSOR_ARCHITEW6432%"=="ARM64" set "PROCESSOR_NAME=ARM64"

echo Your computer:
echo   Windows:    %WINDOWS_VERSION%
echo   Processor:  %PROCESSOR_NAME%
echo.
echo BCC supports Windows on ARM64 only.
echo.

if /I "%PROCESSOR_NAME%"=="ARM64" goto SHOW_COMPUTER_SUPPORTED

echo ================================================================
echo   THIS COMPUTER IS NOT SUPPORTED BY BCC
echo ================================================================
echo.
echo   BCC currently runs on Windows on ARM64 only, and this Windows
echo   reports a %PROCESSOR_NAME% processor.
echo.
echo   BCC might not work here. If it does run, nice, but this is not a
echo   supported setup, so do not count on it.
echo.
echo   Other operating systems and other processors are NOT currently
echo   supported, and there is no date for when they will be.
echo.
echo   If you want to follow BCC development builds, get a Windows on
echo   ARM64 laptop. Without one you may not be able to run BCC natively
echo   at all.
echo.
echo   BCC might run under Wine or an emulator, but that has not been
echo   tested. Only Windows on ARM64 has been tested, and it is the only
echo   thing that works today.
echo.
echo ================================================================
echo.
echo Press any key to try anyway, or close this window to stop.
pause >nul
echo.

set "COMPUTER_SUPPORTED=no"

exit /b 0

:SHOW_COMPUTER_SUPPORTED

echo This is Windows on ARM64, the one kind of computer BCC is built for
echo and tested on today.
echo.

set "COMPUTER_SUPPORTED=yes"

exit /b 0

REM ================================================================
REM Take out files that are no longer part of BCC
REM ================================================================

REM An update adds and replaces files and never deletes one, so a folder that had a file this
REM release took out of BCC still has it, and bcc verify would build or run it. These are the
REM files of the Registry library, which release 1.206.0 took out (the files of bcc associate,
REM which 1.201.0 took out, are no longer listed: a folder that has run 1.201.0 has none). A
REM release that takes out more files adds them here and takes these away.
:REMOVE_OBSOLETE
set "OBSOLETE_FOUND="

for %%F in (runtime\library\registry.bcc tests\registrykeys.bcc) do (
    if exist "%%F" (
        set "OBSOLETE_FOUND=1"
        del /f /q "%%F"
        if exist "%%F" (
            echo [FAILED] Could not remove %%F.
            exit /b 1
        )
        echo [OK] Removed %%F, which is no longer part of BCC.
        call :NOTE "removed %%F (no longer part of BCC)"
    )
)

if defined OBSOLETE_FOUND echo.
exit /b 0

REM ================================================================
REM Calculate deterministic source-tree state
REM ================================================================
REM The PowerShell script is built in the TSS variable one piece at a time
REM and run with Invoke-Expression. It has no pipe and no caret escaping,
REM so cmd.exe cannot change it on the way in. (The old one-line command used
REM ^| inside a double-quoted string, where cmd keeps the caret, so
REM PowerShell was handed "^|" and failed with a Where-Object error that the
REM launcher then stored as if it were the hash.) The script prints one line,
REM "STATE <64 hex digits>" or "FAIL <reason>", and only a STATE line is used.
REM
REM The walk leaves out build, seed, .git, and PROJECT_CONTEXT_EXPORTS at the top
REM of the BCC folder, and any folder anywhere whose name starts with .bcc- (the
REM revision, run log, lease, and temporary folders Studio writes while it is in
REM use). Without that, using Studio changed the digest and the next launch ran
REM every test again.

:CALCULATE_TREE_STATE

set "CURRENT_STATE="
set "TREE_STATE_ERROR="

set "TSS=$ErrorActionPreference='Stop'; try {"
set "TSS=%TSS% $root=(Get-Location).Path;"
set "TSS=%TSS% $keep=@('.bcc','.bccdoc','.bccpkg','.bccv','.args','.expected','.exit','.input');"
set "TSS=%TSS% $skipTop=@('build','seed','.git','PROJECT_CONTEXT_EXPORTS');"
set "TSS=%TSS% $found=New-Object System.Collections.Generic.List[string];"
set "TSS=%TSS% function Walk($dir,$top) {"
set "TSS=%TSS% foreach ($f in [System.IO.Directory]::GetFiles($dir)) { if ($keep -contains [System.IO.Path]::GetExtension($f).ToLowerInvariant()) { $found.Add($f) } };"
set "TSS=%TSS% foreach ($d in [System.IO.Directory]::GetDirectories($dir)) {"
set "TSS=%TSS% $n=[System.IO.Path]::GetFileName($d);"
set "TSS=%TSS% if ($n.StartsWith('.bcc-')) { continue };"
set "TSS=%TSS% if ($top -and ($skipTop -contains $n)) { continue };"
set "TSS=%TSS% Walk $d $false } };"
set "TSS=%TSS% Walk $root $true;"
set "TSS=%TSS% $names=[string[]]$found.ToArray();"
set "TSS=%TSS% [System.Array]::Sort($names,[System.StringComparer]::Ordinal);"
set "TSS=%TSS% $mem=New-Object System.IO.MemoryStream;"
set "TSS=%TSS% foreach ($f in $names) {"
set "TSS=%TSS% $rel=$f.Substring($root.Length+1).Replace('\','/');"
set "TSS=%TSS% $b=[System.Text.Encoding]::UTF8.GetBytes($rel+[string][char]10); $mem.Write($b,0,$b.Length);"
set "TSS=%TSS% $b=[System.IO.File]::ReadAllBytes($f); $mem.Write($b,0,$b.Length); $mem.WriteByte(10) };"
set "TSS=%TSS% $launcher=$root+'\BCC Studio.bat';"
set "TSS=%TSS% if (Test-Path -LiteralPath $launcher) {"
set "TSS=%TSS% $b=[System.Text.Encoding]::UTF8.GetBytes('BCC Studio.bat'+[string][char]10); $mem.Write($b,0,$b.Length);"
set "TSS=%TSS% $b=[System.IO.File]::ReadAllBytes($launcher); $mem.Write($b,0,$b.Length) };"
set "TSS=%TSS% $mem.Position=0;"
set "TSS=%TSS% $hash=[System.Security.Cryptography.SHA256]::Create().ComputeHash($mem);"
set "TSS=%TSS% 'STATE '+[System.BitConverter]::ToString($hash).Replace('-','').ToLowerInvariant()"
set "TSS=%TSS% } catch { 'FAIL '+($_.Exception.Message -replace '[^A-Za-z0-9 .,:_/-]','?') }"

for /f "usebackq tokens=1,* delims= " %%A in (`powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "Invoke-Expression $env:TSS"`) do (
    if "%%A"=="STATE" if not defined CURRENT_STATE set "CURRENT_STATE=%%B"
    if "%%A"=="FAIL" set "TREE_STATE_ERROR=%%B"
)

set "TSS="

if not defined CURRENT_STATE (
    if defined TREE_STATE_ERROR echo [..] PowerShell reported: %TREE_STATE_ERROR%
    exit /b 1
)

exit /b 0

REM ================================================================
REM Preserve top-level files from build
REM ================================================================

:ORGANIZE_BUILD

if not exist "%RUN_OUTPUT%" (
    mkdir "%RUN_OUTPUT%"

    if errorlevel 1 (
        echo [FAILED] Could not create:
        echo          %RUN_OUTPUT%
        exit /b 1
    )
)

REM Only top-level files are moved. Directories under build remain.
for /f "delims=" %%F in ('dir /b /a-d "build" 2^>nul') do (
    if /I not "%%F"=="stage2.exe" (
        if /I not "%%F"=="stage3.exe" (
            call :MOVE_WITH_RETRY "build\%%F" "%RUN_OUTPUT%\%%F"

            if errorlevel 1 (
                echo [FAILED] Could not preserve:
                echo          build\%%F
                echo.
                echo The file remains in build.
                echo No deletion was attempted.
                exit /b 1
            )
        )
    )
)

call :NOTE "moved the top-level files of build to this folder, and kept build\stage2.exe and build\stage3.exe"

echo [OK] Top-level build artifacts were preserved in:
echo      %RUN_OUTPUT%
echo.
echo [OK] Existing build subdirectories were left untouched.
echo [OK] build\stage2.exe and build\stage3.exe were retained when present.

exit /b 0

REM ================================================================
REM Move one file with retries for transient Windows locks
REM ================================================================

:MOVE_WITH_RETRY

set "MOVE_SOURCE=%~1"
set "MOVE_TARGET=%~2"
set "MOVE_ATTEMPT=0"

:MOVE_RETRY

move /y "%MOVE_SOURCE%" "%MOVE_TARGET%" >nul 2>&1

if not errorlevel 1 exit /b 0

set /a MOVE_ATTEMPT+=1 >nul

if %MOVE_ATTEMPT% GEQ 5 exit /b 1

powershell.exe -NoProfile -Command "Start-Sleep -Milliseconds 400" >nul 2>&1

goto MOVE_RETRY

REM ================================================================
REM Failure handling
REM ================================================================

:FAIL

call :NOTE_LEDGER "after the stop"
call :NOTE "finished %DATE% %TIME%: STOPPED, a required step failed (the step is in the output above)"

REM No failed pipeline is allowed to retain a successful-state marker.
if exist "%VALIDATED_STATE%" del /q "%VALIDATED_STATE%" >nul 2>&1

echo.
echo [..] Preserving available top-level build artifacts before stopping.
echo.

call :ORGANIZE_BUILD

if errorlevel 1 (
    goto FAIL_NO_ORGANIZE
)

echo.
echo ================================================================
echo                           BCC STOPPED
echo ================================================================
echo.
echo BCC stopped at the failed required step above.
echo Nothing after that required step was attempted.
echo.
echo The current source tree is NOT recorded as verified.
echo Studio was NOT opened.
echo.
echo Generated diagnostics and build artifacts were preserved in:
echo   %RUN_OUTPUT%
echo.
pause
exit /b 1

:FAIL_AFTER_ORGANIZE

call :NOTE "finished %DATE% %TIME%: STOPPED, Studio could not be started"

if exist "%VALIDATED_STATE%" del /q "%VALIDATED_STATE%" >nul 2>&1

echo.
echo ================================================================
echo                           BCC STOPPED
echo ================================================================
echo.
echo Preparation completed, but Windows could not start BCC Studio.
echo.
echo Studio executable:
echo   %STUDIO_EXE%
echo.
echo The validation record was removed so the complete pipeline will
echo run again on the next launch.
echo.
pause
exit /b 1

:FAIL_NO_ORGANIZE

call :NOTE "finished %DATE% %TIME%: STOPPED, artifact organization failed"

if exist "%VALIDATED_STATE%" del /q "%VALIDATED_STATE%" >nul 2>&1

echo.
echo ================================================================
echo                           BCC STOPPED
echo ================================================================
echo.
echo BCC stopped at the failed required step above.
echo Artifact organization also failed.
echo.
echo No generated files were deliberately deleted.
echo Files that could not be moved remain in build.
echo.
echo The current source tree is NOT recorded as verified.
echo Studio was NOT opened.
echo.
echo Intended artifact destination:
echo   %RUN_OUTPUT%
echo.
pause
exit /b 1

:FAIL_BEFORE_OUTPUT

echo.
echo ================================================================
echo                           BCC STOPPED
echo ================================================================
echo.
echo BCC stopped before artifact storage was initialized.
echo Nothing after the failed step was attempted.
echo No generated files were deliberately deleted.
echo Studio was NOT opened.
echo.
pause
exit /b 1
