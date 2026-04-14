# Research: Features (v1.1)

## Data Completeness (Gap Detection)

### Patterns
1. **Interactive Timeline**: A linear month-row where cada month is a box.
    - Green = Full statement coverage.
    - Red = Missing statement.
    - Yellow = Overlapping or partial data.
2. **Account Completeness Score**: A percentage indicator (e.g., "85% complete for 2024").
3. **Smart Notification**: "You are missing Feb 2024 for Account X. Upload now?"

## Bulk Upload (Multi-File)

### Patterns
1. **Granular Queue**: List of files with individual progress bars.
2. **Non-Blocking Ingestion**: Continue rest of the batch if one file fails (FNB statements are independent).
3. **Duplicate Prevention**: Immediate SHA-256 check on each file as it's dropped, showing "Duplicate" status before the user even clicks "Upload All".
