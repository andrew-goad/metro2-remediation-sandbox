"""Build the reader supplement using the archived v1.0.0 kit's reference inputs."""
from hashlib import sha256
from pathlib import Path
import posixpath
import re
from urllib.parse import urlsplit, urlunsplit
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
DOWNLOADS = ROOT / 'docs/downloads'
ARCHIVE = DOWNLOADS / 'Metro2_PowerShell_Study.zip'
OUTPUT = DOWNLOADS / 'Metro2_PowerShell_Study_Reader_Edition.zip'
DICTIONARY = 'docs/downloads/Metro2_Handoff_Field_Dictionary.md'
SITE = 'https://andrew-goad.github.io/metro2-remediation-sandbox/'
AUDITED_KIT_SHA256 = 'df35bd806aad4bc912f7b45599aaf2be1a5d5e3a9251bb98f59af4a7d84f5f7c'
LOCAL_README = """# Run a private Metro 2 simulation

Use PowerShell 5.1 or 7+, PostgreSQL 15+ with the psql client, and a login that can create a database. Python 3.10+ builds the optional local account explorer. Extract the whole ZIP into a new folder, then open PowerShell there.

1. [Set up and run the 187-account study](tools/RUN_STUDY.md#open-a-private-187-account-study). The four-month example uses a new database and output directory. Its explorer contains your own generated accounts.
2. Open the resulting `manual_review_handoff.xlsx` or `manual_review_analysis.csv`. The analyst CSV labels internal modeled ratings and standard Field 17B applicability for each side. [Read the field dictionary](docs/downloads/Metro2_Handoff_Field_Dictionary.md).
3. [Compare three and four required months](tools/RUN_STUDY.md#compare-two-cure-thresholds-on-the-same-synthetic-population) or [inspect the regression controls](tests/README.md). [DBeaver export instructions](tools/README.md) cover existing studies.

## Evidence

[Business requirements](BUSINESS_REQUIREMENTS.md) · [Validation](VALIDATION.md) · [Code audit](CODE_AUDIT.md) · [Changelog](CHANGELOG.md) · [License](LICENSE)

The [published teaching site](https://andrew-goad.github.io/metro2-remediation-sandbox/) and its [25,000-account reviewer queue](https://andrew-goad.github.io/metro2-remediation-sandbox/manual-review/index.html) are online companions. The included template supports an offline explorer after exporting your own database.
"""


def map_target(name, target, members):
    url = urlsplit(target)
    if not url.path or url.scheme or url.netloc:
        return target
    member = posixpath.normpath(posixpath.join(posixpath.dirname(name), url.path))
    if member in members or any(candidate.startswith(member.rstrip('/') + '/') for candidate in members):
        return target
    if member.startswith('docs/'):
        return urlunsplit(url._replace(path=SITE + member[5:]))
    if (ROOT / member).is_file():
        return urlunsplit(url._replace(path='https://github.com/andrew-goad/metro2-remediation-sandbox/blob/main/' + member))
    raise ValueError(f'{name} links outside the kit: {target}')


def main():
    if sha256(ARCHIVE.read_bytes()).hexdigest() != AUDITED_KIT_SHA256:
        raise ValueError('Archived kit differs from its audited checksum')
    with ZipFile(ARCHIVE) as original:
        files = {name: original.read(name) for name in original.namelist()}
    # For the source and documentation use the checkout. Preserve the original
    # reference modules and lineage receipt from the pinned archive.
    for name in list(files):
        path = ROOT / name
        if path.is_file() and (name.endswith('.md') or name.startswith(('tools/', 'tests/', 'src/'))):
            files[name] = path.read_bytes()
    # The saved-study verifier reads the repository's archived workbook and CSV.
    files['README.md'] = LOCAL_README.encode()
    files['LICENSE'] = (ROOT / 'LICENSE').read_bytes()
    files[DICTIONARY] = (ROOT / DICTIONARY).read_bytes()
    files['START_HERE.txt'] = b'Open README.md in this extracted folder for setup, the 187-account quickstart and the reviewer files.\n'
    for name in list(files):
        if name.endswith('.md'):
            files[name] = re.sub(r'\]\(([^)]+)\)', lambda m: '](' + map_target(name, m[1], files) + ')', files[name].decode()).encode()
    temp = OUTPUT.with_suffix('.tmp')
    try:
        with ZipFile(temp, 'w') as out:
            for name, data in sorted(files.items()):
                entry = ZipInfo(name, date_time=(2026, 11, 28, 0, 0, 0))
                entry.external_attr = 0o100644 << 16
                out.writestr(entry, data, compress_type=ZIP_DEFLATED, compresslevel=9)
        temp.replace(OUTPUT)
    finally:
        temp.unlink(missing_ok=True)


if __name__ == '__main__':
    main()
