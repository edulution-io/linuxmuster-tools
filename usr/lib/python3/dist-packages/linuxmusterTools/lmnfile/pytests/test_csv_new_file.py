"""
A CSV file that does not exist yet can be written, e.g. the first devices.csv
of a new school.
"""

import pytest
from linuxmusterTools.lmnfile import LMNFile


FIELDS = ['room', 'hostname']


def test_write_creates_the_file(tmp_path):
    f = tmp_path / 'agy.devices.csv'
    with LMNFile(str(f), 'w', fieldnames=FIELDS) as csv_file:
        csv_file.write([{'room': 'r1', 'hostname': 'pc01'}])
    assert f.read_text(encoding='utf-8') == 'r1;pc01\n'
    # neither a temporary file nor a backup of nothing
    assert [p.name for p in tmp_path.iterdir()] == ['agy.devices.csv']


def test_write_an_empty_list_creates_an_empty_file(tmp_path):
    f = tmp_path / 'agy.devices.csv'
    with LMNFile(str(f), 'w', fieldnames=FIELDS) as csv_file:
        csv_file.write([])
    assert f.read_text(encoding='utf-8') == ''


@pytest.mark.parametrize('mode', ['r', 'r+'])
def test_reading_a_missing_file_still_fails(tmp_path, mode):
    f = tmp_path / 'agy.devices.csv'
    with pytest.raises(FileNotFoundError) as error:
        with LMNFile(str(f), mode, fieldnames=FIELDS):
            pass
    assert error.value.filename == str(f)
    assert not f.exists()


def test_a_missing_directory_still_fails(tmp_path):
    with pytest.raises(FileNotFoundError):
        with LMNFile(str(tmp_path / 'missing' / 'devices.csv'), 'w', fieldnames=FIELDS) as csv_file:
            csv_file.write([])


@pytest.mark.parametrize('mode', ['r', 'w'])
def test_a_dangling_symlink_is_kept(tmp_path, mode):
    link = tmp_path / 'agy.devices.csv'
    link.symlink_to(tmp_path / 'missing.csv')
    with pytest.raises(FileNotFoundError):
        with LMNFile(str(link), mode, fieldnames=FIELDS) as csv_file:
            csv_file.write([{'room': 'r1', 'hostname': 'pc01'}])
    assert link.is_symlink()
    assert [p.name for p in tmp_path.iterdir()] == ['agy.devices.csv']


@pytest.mark.parametrize('mode', ['r', 'w'])
def test_other_errors_of_the_path_are_kept(tmp_path, mode):
    (tmp_path / 'dir.csv').mkdir()
    with pytest.raises(IsADirectoryError):
        with LMNFile(str(tmp_path / 'dir.csv'), mode, fieldnames=FIELDS):
            pass
    (tmp_path / 'file').write_text('')
    with pytest.raises(NotADirectoryError):
        with LMNFile(str(tmp_path / 'file' / 'devices.csv'), mode, fieldnames=FIELDS):
            pass
