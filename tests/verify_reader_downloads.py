"""Verify the 25,000-case analyst export against the archived queue and workbook."""
import csv
from hashlib import sha256
from pathlib import Path
import xml.etree.ElementTree as ET
from zipfile import ZipFile

DOWNLOADS = Path(__file__).resolve().parents[1] / 'docs/downloads'
NS = {'x': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
RENAMED = {
    'original_payment_rating_17b': 'original_internal_modeled_payment_rating',
    'proposed_effective_rating_17b': 'proposed_internal_modeled_payment_rating',
}
STANDARD = ('original_standard_17b_applicability_2020', 'proposed_standard_17b_applicability_2020')


def verify():
    def rows(name):
        with (DOWNLOADS / name).open(encoding='utf-8-sig', newline='') as stream:
            return list(csv.DictReader(stream))

    with ZipFile(DOWNLOADS / 'Metro2_PowerShell_Study_Reader_Edition.zip') as kit:
        readme = kit.read('README.md').decode()
        assert '(tools/RUN_STUDY.md#open-a-private-187-account-study)' in readme
        guide = kit.read('tools/RUN_STUDY.md').decode()
        first_command = guide.split('```powershell\n', 1)[1].splitlines()[0]
        assert '-AccountCount 187 -CureMonths 4' in first_command
        assert guide.index('## Open a private 187-account study') < guide.index(first_command)
    with ZipFile(DOWNLOADS / 'Metro2_25000_Results.zip') as results:
        assert 'READ_RESULTS.md' in results.namelist()

    archived = rows('Metro2_Manual_Review_25000.csv')
    analyst = rows('Metro2_Manual_Review_Analysis_25000.csv')
    with ZipFile(DOWNLOADS / 'Metro2_Manual_Review_25000.xlsx') as workbook:
        sheet = ET.fromstring(workbook.read('xl/worksheets/sheet1.xml')).findall('x:sheetData/x:row', NS)
    assert len(archived) == len(analyst) == len(sheet) - 1 == 3048
    assert {RENAMED.get(k, k) for k in archived[0]} | set(STANDARD) == set(analyst[0])
    for original, labeled, excel in zip(archived, analyst, sheet[1:]):
        assert all(labeled[RENAMED.get(k, k)] == v for k, v in original.items())
        cells = {cell.get('r').rstrip('0123456789'): ''.join(cell.itertext()) for cell in excel}
        assert original['account'] == cells['A']
        assert (labeled[STANDARD[0]], labeled[STANDARD[1]]) == (cells['U'], cells['Y'])
    for account, expected in {'24064': ('84', '6'), '17899': ('71', '1')}.items():
        row = next(r for r in analyst if r['account'] == account)
        assert (row['original_status_17a'], row[RENAMED['original_payment_rating_17b']]) == expected
        assert (row['proposed_effective_status_17a'], row[RENAMED['proposed_effective_rating_17b']]) == ('11', '0')
        assert row[STANDARD[0]] == row[STANDARD[1]] == 'Blank for this status'
    for line in (DOWNLOADS / 'Metro2_Release_SHA256.txt').read_text().splitlines():
        expected, name = line.split('  ', 1)
        assert sha256((DOWNLOADS / name).read_bytes()).hexdigest() == expected, name
    print('Verified 3,048 case rows, 73,152 original cells, 6,096 workbook applicability notes and release download hashes.')


if __name__ == '__main__':
    verify()
