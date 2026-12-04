puto # HandySpeak

## Project description

This is a project the sole goal of which is to build a cross-platform AAC
(Augmentative and Alternative Communication) tablet app for children with
physical or speech disabilities. Primary target: tablet (iOS & Android).

Core purpose: Let non-verbal or speech-impaired kids type messages and play
them back as synthesized speech, so they can communicate with peers
independently.

The app supports **three UI languages: English, Czech, and Ukrainian**
(English is the localization template; Czech and Ukrainian are secondary
locales). Children work in a parent-configured language set of one or two
languages; UI chrome is pinned to the main language (ADR-0002,
`docs/adr/`).

## Technology stack

- **Flutter** (Dart SDK `>=3.4.0 <4.0.0`), Material Design. App name/package:
  `handy_speak`, version in `pubspec.yaml`.
- **State management:** `provider` + `ChangeNotifier`. Controllers live in
  `lib/state/` and are injected via `MultiProvider` in `lib/main.dart`.
- **Text-to-speech:** `flutter_tts` (`lib/services/speech_service.dart`).
- **Local persistence:** `shared_preferences`, wrapped by
  `lib/services/storage_service.dart`.
- **Localization:** `flutter_localizations` + `intl`, ARB-driven
  (`lib/l10n/`, configured by `l10n.yaml`).
- **Android:** JVM 17, namespace `com.handyspeak.handy_speak`, Flutter-default
  min/target SDK; launcher-icon `minSdk` 21.
- **Linting:** `flutter_lints` (`analysis_options.yaml`).
- **Build/codegen tooling:** `flutter_launcher_icons`,
  `flutter_native_splash` (brand color `#1fa567`).

## Platforms

Tablet, **landscape-first** (orientation locked in `lib/main.dart`).
**Android is primary today; iOS is a stated target, currently deferred
pending Mac access.** Every design and plan should note iOS-specific concerns
(safe areas, touch semantics) even while building Android-only, so they
aren't a fresh discovery later.

## Project layout

```
lib/
  core/        theme, app_language, text_display
  data/        static content: keyboard_layouts, symbol_categories, phrases_data, pictograms
  services/    speech_service (TTS), storage_service (shared_preferences)
  state/       ChangeNotifier controllers: composer, language, phrases, settings
  widgets/     UI; home_page.dart is the root screen
  l10n/        ARB sources (app_en.arb = template, app_cs.arb, app_uk.arb) + generated app_localizations*.dart
  main.dart    entry point; orientation lock, DI wiring
test/               headless widget/unit tests
integration_test/   device smoke suite (the only on-device suite)
planning/           INITIAL_IMPLEMENTATION_PLAN.md + per-feature ADDENDUM plans (design source of truth)
docs/               design notes (e.g. forgiving-taps.md)
handoff/            original handoff archive (_extracted/ is gitignored)
```

## Common commands

```bash
puro flutter run                       # run on connected device/emulator
puro flutter analyze                   # static analysis (fails the build on lint errors)
puro flutter test                      # Dart VM, no device — every test/*_test.dart (fast agent self-check)
puro flutter test integration_test/    # device smoke (Android only, run manually with -d <device>)
dart run flutter_launcher_icons   # regenerate app icons
dart run flutter_native_splash:create   # regenerate native splash screens
puro flutter run --dart-define-from-file=dart_defines.json   # telemetry on (copy dart_defines.example.json, fill DSN)
puro flutter build apk --release --dart-define-from-file=dart_defines.json   # release build with telemetry
```

Run every command through **Puro** (`puro flutter …` / `puro dart …`); `puro`
is on PATH and auto-selects the `handyspeak` env. The bare `flutter` is not on
PATH (per-env isolation).

Feature tests are headless, in feature-slug files under `test/unit/` and
`test/behavior/` (see the `handyspeak-suites` skill). The only
`integration_test/` consumer is the device smoke — a manual, per-release
Android run (`puro flutter test integration_test/device_smoke_test.dart
-d <device>`); per-feature integration pairs are retired.

## Conventions

- **Localization:** edit only `lib/l10n/app_en.arb` (template) and the
  secondary `app_cs.arb` / `app_uk.arb`. Never hand-edit
  `app_localizations*.dart` — regenerate with
  `puro flutter gen-l10n` (also regenerated on build); the generated files
  are committed.
- **Adding a feature:** put controllers in `lib/state/`, static content in
  `lib/data/`, UI in `lib/widgets/`; wire new controllers into `MultiProvider`
  in `lib/main.dart`.
- **Accessibility-first audience** (motor + speech impairments): for small
  tappable targets use `ForgivingTap` (`lib/widgets/forgiving_tap.dart`), not
  `InkWell.onTap`. Plain `InkWell` cancels a tap once the pointer drifts past
  `kTouchSlop`, which silently drops input for this audience. Full rationale
  and migration list in `docs/forgiving-taps.md`.
- **Per-feature tracking:** substantial features get an ADDENDUM plan in
  `planning/` paired with feature tests in `test/unit/` + `test/behavior/`.
  Follow that shape for new work via the `handyspeak-suites` skill
  (`.agents/skills/` — the cross-agent standard skills home, read natively
  by DSH and pi; the Claude Code `.claude/skills/` bridge is deferred)
  when creating or updating a suite. The device smoke under
  `integration_test/` is the only on-device suite and stays a single
  per-release pair.
- **Inputs:** the card-input idiom (surface2 fill, 16 px radius, divider
  border → primary on focus) lives in `AppTheme`'s `InputDecorationTheme`
  — never hand-roll `InputDecoration` chrome per field. Dropdowns follow
  the `LanguageDropdownField` recipe in
  `lib/widgets/settings/language_dropdown_field.dart`
  (closed state = bare text line; never fixed heights — inputs must grow
  with system text scale; parity pinned by the addendum04 height tests).
- **Brand color:** `#1fa567`. Theme tokens live in `lib/core/theme.dart`.
- **Telemetry:** Sentry errors/crashes plus two timing transactions
  (`tts/speak`, `tts/ready`; ADR-0004, ADDENDUM-06, ADDENDUM-07). The
  DSN is public-by-design but never committed: `dart_defines.json` (repo
  root, gitignored) is created from `dart_defines.example.json`; without it
  telemetry compiles in disabled mode. `SENTRY_AUTH_TOKEN`, if ever needed
  for debug-symbol upload, is an env var on the build machine — never a
  define, never committed.
- **Factory:** agent work runs through the factory in `docs/factory/` —
  two flows, continuous improvement
  (`docs/factory/continuous-improvement/context.md`) and new feature
  (`docs/factory/new-feature/context.md`), sharing one tail (conductor →
  builder → gatekeeper → human merge). Agent team in `.claude/agents/`:
  conductor, surveyor, cross-examiner, challenger, specifier, planner,
  builder, gatekeeper; the root session acts as the conductor — it reads
  and follows `.claude/agents/conductor.md` (never spawned as a subagent).
  Factory-wide rules (work-order brief, gate, who commits, progress
  ledger, spec lifecycle, retro) live in `docs/factory/README.md`.
