# 06_Curriculum Changelog

---

## [1.1.2] - 2027-01-01 - First passing level and wider slow-track rebuild

This is the second interim snapshot of the Brisart Research Archive TFL + SST curriculum. It is the first build with a level that passes independent editorial review: SST Grade 10. To pass, every one of its files scored at least 8.5/10, no major defect remained, and its difficulty and age-fit checks held. Many other levels on both slow tracks have been rebuilt from new plans or gone through another fix round. They are not yet marked as passing.

The Brisart Difficulty Standard now ships at the top level of the package as a standalone document. Every rebuilt level is written and reviewed against it: a 0–100 score on five dimensions, following one straight line from Pre-K (about 2) to Field Stewardship (about 98), with quarters that climb inside each level and a final that is the most demanding paper of the year.

The three source manuscripts are unchanged. The fast tracks, and the slow-track levels from College 1 upward that have not yet been rebuilt, still carry their earlier text. Some levels were still being fixed when this build was taken: TFL Grade 6, TFL College 2, SST Grade 4 and SST Grade 9. Their latest edits are included but have not yet been reviewed.

### Added
- `BRISART_DIFFICULTY_STANDARD.md` at the package root: the five dimensions and their anchors, the target line, level and quarter targets, fast-track spans, the pass rule, age fit and paper budgets.
- TFL Slow, Kindergarten: Quarters 2 and 3, rebuilt (31 files each), plus the earlier Quarters 1 and 4.
- TFL Slow, Doctoral Year 1 ("Specification Audit"): Quarters 1–4 written from the new plan (19 files each).
- Year-end files (grade overview, final exam and key, six Student_Activities files) for TFL Grade 8, TFL Grade 12, TFL Master's Year 1 and SST Grade 5.
- SST Slow, Grade 5: Quarters 1–4 rebuilt (31 files each).

### Changed
- Fix rounds finished and synced:
  - TFL Grades 1, 2, 3, 4, 7, 10 and 11;
  - SST Grades 1, 2 and 10.
- SST Grade 1: characters renamed where they shared a name with a different SST Kindergarten character (Coco, Gus).
- SST Grade 5: Marisol and Hattie renamed to Catalina and Elodie in the year-end files; the quarters are being brought into line.
- Early-years assessment (Pre-K to Grade 2): every paper now states its one-to-one sittings, adult minutes and the days it takes for a full class.

### Fixed
- Assessment items that reused a case taught in a lesson, printout or homework, across the levels fixed this round.
- Quizzes, tests and finals that could not be finished in their time, or that needed more reading or writing per point than the age band allows.
- Finals that were easier than the Q4 test; quarters whose difficulty fell rather than climbed.
- Keys that broke their own marking rules, gave too few points for a correct verdict with a correct reason, or disagreed with the lesson that taught the rule.
- Invented characters who had the same name as a different person in another grade.
- Pupil-read text above the reading level of the grade (SST Grade 3 printouts rewritten).

---

## [1.1.1] - 2026-12-31 - Partial TFL and SST curriculum rebuild

This release updates selected levels in the TFL and SST Slow tracks and standardizes teaching-guide navigation across all four tracks. Rebuilt content remains in review. The 18 bands across both Fast tracks retain their existing lessons and assessments.

The curricula illustrate two unvalidated frameworks. Scored work uses invented data. This release does not establish framework validity or classroom effectiveness.

### Changed

- `TFL_Curriculum_Slow`: Rebuilt Pre-K, Grades 1–4, 6, 7, and 9–11, and College 2. Rebuilt quarter materials for Grades 8 and 12 and Master’s 1; level-wide files for those three levels remain in progress.
- `SST_Curriculum_Slow`: Rebuilt Pre-K, Kindergarten, Grades 1–3, 6, 9, and 10. Rebuilt Grade 4 quarter materials; its level-wide files remain in progress.
- Reworked lessons, printouts, homework, quizzes, tests, projects, keys, and rubrics in rebuilt levels. Assessment cases differ from taught cases and were checked for reuse within and across levels and tracks.
- Applied the Brisart Difficulty Standard to rebuilt material as an internal design target, not a measured difficulty scale. The planned 0–100 progression places Pre-K at 2 and Field Stewardship at 98 and increases demand across quarters and assessment papers. From Grade 3, pupil reading load is capped. Pre-K through Grade 2 use one-to-one or private-sheet assessment with staff-time budgets. Assessment papers use band-specific time, reading, and writing budgets per point.
- Renamed the start-here folders to `00_Teaching_Guide` in all four tracks. Links and bookmarks to the former paths need to be updated.

### Fixed

- Checked quotations in rebuilt materials against the manuscripts. Removed unsupported statements about fixed window lengths, conditional determinism, bounded `E(t)`, and guarantee sets, or labeled them as classroom conventions.
- Revised lessons to address unresolved source distinctions: TFL’s treatment of affect in the Core material, unspecified window length and integration function, and Core versus Exploratory scope; SST notation without a crosswalk and differences between versions 5.0 and 5.1 in how validation is described.
- Checked timing sums, point totals, and answer-key numbering by script. These checks verify internal consistency, not actual classroom pacing or effectiveness.

### Removed

- Removed two `PACKAGE_MANIFEST.json` files and seven duplicate start-here files.
- Removed a production note from seven SST teaching-guide files.

### Rebuild status

The following Slow levels still contain original material and may retain unsupported claims:

- **TFL:** Kindergarten (in progress), Grade 5, College 1, 3, and 4, Master’s 2, Doctoral 1–4, Postdoctoral, Faculty, and Field Stewardship.
- **SST:** Grade 5 (in progress), Grades 7, 8, 11, and 12, College 1–4, Master’s 1–2, Doctoral 1–4, Postdoctoral, Faculty, and Field Stewardship.

---

## [1.1.0] - 2026-12-30 - Initial SST curriculum release

First release of the Simulation Synchronization Theory (SST) curriculum. This version applies to SST, not TFL.

### Added

- `SST_Curriculum_Fast` and `SST_Curriculum_Slow`: Published the initial SST teaching materials.

---

## [1.0.0] - 2026-09-23 - Initial TFL curriculum release

First release of the TFL curriculum. This version applies to TFL, not SST.

### Added

- Published the initial TFL curriculum under `06_Curriculum`.
