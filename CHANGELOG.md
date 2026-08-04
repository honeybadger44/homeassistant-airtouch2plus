# Changelog

Notable changes to this fork will be recorded here.

## Unreleased

### Changed

- Clarified fork ownership, upstream credit, installation, and project goals.
- Added basic repository housekeeping in preparation for focused development.
- Added a read-only status refresh every five seconds so external changes appear
  in Home Assistant without first operating a control.
- Changed zone airflow controls from 1% to 5% steps.
- Report unavailable current and target temperatures as unavailable instead of
  incorrectly displaying 0 degrees.
- Display climate temperatures to one decimal place instead of forcing them to
  whole degrees.

### Added

- Added a separate Touchpad 1 reported-temperature number entity. Setting it
  sends one native temperature report from 0.0 to 40.0 degrees Celsius; Home
  Assistant automations control any repetition.
- Prepared the integration version 0.3.0 for this new capability.

### Planned

- Improve reconnect behaviour.
- Add read-only touchpad-temperature reporting.
